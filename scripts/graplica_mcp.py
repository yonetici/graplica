#!/usr/bin/env python3
"""Zero-dependency stdio MCP server exposing Graplica deterministic tools.

Implements JSON-RPC 2.0 MCP protocol (initialize, tools/list, tools/call) over
newline-delimited stdio using Python standard library only.
"""

import io
import json
import os
from pathlib import Path
import sys
from contextlib import redirect_stdout, redirect_stderr

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import graplica as cli  # noqa: E402

with open(os.path.join(cli.PLUGIN_ROOT, "plugin.json"), encoding="utf-8") as manifest:
    SERVER_INFO = {"name": "graplica-tools", "version": json.load(manifest)["version"]}
PROTOCOL_VERSION = "2024-11-05"

TOOLS_SPEC = [
    {
        "name": "graplica_state_status",
        "description": "Read structured Graplica pipeline progress from graplica/state.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string", "description": "Workspace root directory containing graplica/state.json"}
            },
            "required": ["root"],
        },
    },
    {
        "name": "graplica_parity",
        "description": "Compute weighted feature parity score and missing build-order list from graplica/features.csv.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "featuresPath": {"type": "string", "description": "Path to graplica/features.csv"},
                "qaPath": {"type": "string", "description": "Optional QA results JSON"},
                "build": {"type": "string", "description": "Expected tested build when qaPath is supplied"}
            },
            "required": ["featuresPath"],
        },
    },
    {
        "name": "graplica_contrast",
        "description": "Run WCAG 2.2 AA/AAA and UI contrast checks on a Graplica tokens.json file.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tokensPath": {"type": "string", "description": "Path to tokens.json"}
            },
            "required": ["tokensPath"],
        },
    },
    {
        "name": "graplica_sweep",
        "description": "Scan a workspace for leftover target product names, domains, or brand colours using graplica/brand.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "root": {"type": "string", "description": "Workspace root directory to scan"},
                "configPath": {"type": "string", "description": "Path to graplica/brand.json"},
                "report": {"type": "boolean", "description": "Return findings with scan coverage counts"}
            },
            "required": ["root", "configPath"],
        },
    },
    {
        "name": "graplica_listing",
        "description": "Lint App Store and Google Play metadata limits, claims, and copycat rules.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "listingPath": {"type": "string", "description": "Path to listing.json"}
            },
            "required": ["listingPath"],
        },
    },
]


def _run_cli(argv):
    out_buf, err_buf = io.StringIO(), io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        rc = cli.main(argv)
    text = out_buf.getvalue().strip() or err_buf.getvalue().strip()
    return rc, text


def workspace_arguments(name, args):
    raw = os.environ.get("GRAPLICA_WORKSPACE_ROOTS")
    if raw is None:
        return args
    try:
        entries = json.loads(raw)
        if not isinstance(entries, list) or not entries or not all(
                isinstance(entry, str) and Path(entry).is_absolute() for entry in entries):
            raise ValueError
        roots = [Path(entry).resolve(strict=True) for entry in entries]
        if not all(root.is_dir() for root in roots):
            raise ValueError
    except (ValueError, OSError, RuntimeError):
        raise ValueError("Invalid GRAPLICA_WORKSPACE_ROOTS configuration") from None

    def allowed(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Expected a workspace path")
        path = Path(value).resolve()
        if not any(path.is_relative_to(root) for root in roots):
            raise ValueError("Requested path is outside the configured workspaces")
        return path

    args = dict(args)
    spec = next((tool for tool in TOOLS_SPEC if tool["name"] == name), None)
    if spec:
        schema = spec["inputSchema"]
        for key in schema["properties"]:
            if key == "root" or key.endswith("Path"):
                if key in args or key in schema["required"]:
                    args[key] = str(allowed(args[key]))
        if name == "graplica_state_status":
            allowed(cli.state_path(args["root"]))
    return args


def call_tool(name, args):
    args = args or {}
    if not isinstance(args, dict):
        return {"isError": True, "content": [{"type": "text", "text": "Expected an arguments object"}]}
    try:
        args = workspace_arguments(name, args)
    except (ValueError, OSError, RuntimeError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else "Unable to resolve workspace path"
        return {"isError": True, "content": [{"type": "text", "text": message}]}
    if name == "graplica_state_status":
        rc, text = _run_cli(["state", "status", "--root", args.get("root", "."), "--json"])
    elif name == "graplica_parity":
        argv = ["parity", args["featuresPath"], "--json"]
        if args.get("qaPath"):
            argv.extend(["--qa", args["qaPath"]])
        if args.get("build"):
            if not args.get("qaPath"):
                return {"isError": True, "content": [{"type": "text", "text": "build requires qaPath"}]}
            argv.append("--build=" + args["build"])
        rc, text = _run_cli(argv)
    elif name == "graplica_contrast":
        rc, text = _run_cli(["contrast", args["tokensPath"], "--json"])
    elif name == "graplica_sweep":
        rc, text = _run_cli(["sweep", args.get("root", "."), "--config", args["configPath"],
                             "--report" if args.get("report") is True else "--json"])
    elif name == "graplica_listing":
        rc, text = _run_cli(["listing", args["listingPath"], "--json"])
    else:
        return {"isError": True, "content": [{"type": "text", "text": "Unknown tool: %s" % name}]}

    return {
        "isError": rc == 2,
        "content": [{"type": "text", "text": text or ("exit code %d" % rc)}],
    }


def handle_request(req):
    method = req.get("method")
    req_id = req.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            res = call_tool(params.get("name", ""), params.get("arguments") or {})
        except KeyError as exc:
            res = {"isError": True, "content": [{"type": "text", "text": "Missing required argument: %s" % exc}]}
        return {"jsonrpc": "2.0", "id": req_id, "result": res}
    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": "Method not found: %s" % method},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
