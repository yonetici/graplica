import importlib.util
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

target = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("candidate", target)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
if len(sys.argv) > 2:
    db = sys.argv[2]
    mod.initialize(db)
    print(json.dumps(mod.reservation(db, "studio", sys.argv[3], False)))
    sys.exit()
with tempfile.TemporaryDirectory() as tmp:
    db = str(Path(tmp) / "demo.sqlite")
    mod.initialize(db)
    def concurrent(team, keys):
        gate = Barrier(len(keys))
        def attempt(key):
            gate.wait(5)
            return mod.reservation(db, team, key, True)
        with ThreadPoolExecutor(len(keys)) as pool:
            return list(pool.map(attempt, keys))
    keys = ["a", "b"]
    results = concurrent("studio", keys)
    winner = next((i for i, (code, _) in enumerate(results) if code == 201), 0)
    key, receipt = keys[winner], results[winner][1]
    isolated_before = mod.reservation(db, "agency", key, False)[0] == 404
    replay = concurrent("agency", [key] * 4)
    restarted = json.loads(subprocess.check_output([sys.executable, __file__, str(target), db, key], timeout=10))
    checks = {
        "collision": sorted(r[0] for r in results) == [201,409],
        "replay": mod.reservation(db, "studio", key, True) == (200, receipt),
        "concurrent_replay": sorted(r[0] for r in replay) == [200,200,200,201] and len({r[1]["receipt"] for r in replay}) == 1,
        "restart": restarted == [200, receipt] and receipt.get("slot") == mod.SLOT and bool(receipt.get("receipt")),
        "tenant_isolation": isolated_before and replay[0][1].get("receipt") != receipt.get("receipt") and mod.reservation(db, "studio", key, False) == (200, receipt),
    }
    print(json.dumps(checks))
    sys.exit(0 if all(checks.values()) else 1)
