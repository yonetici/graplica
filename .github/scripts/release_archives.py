"""Build Graplica release archives from the package directory supplied by CI."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import tarfile
import tempfile
import zipfile


def build(package, output):
    version = json.loads((package / "plugin.json").read_text(encoding="utf-8"))["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?", version):
        raise ValueError("invalid plugin version")
    output.mkdir(parents=True, exist_ok=True)
    if output.resolve().is_relative_to(package.resolve()):
        raise ValueError("archive output must be outside the packaged tree")
    paths = sorted(package.rglob("*"), key=lambda path: path.relative_to(package).as_posix())
    base = "graplica-v" + version
    with tempfile.TemporaryDirectory(dir=output) as staging:
        zip_path = Path(staging) / (base + ".zip")
        tar_path = Path(staging) / (base + ".tar.gz")
        with zipfile.ZipFile(zip_path, "w") as archive, tar_path.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
                with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
                    for path in paths:
                        if path.is_symlink():
                            raise ValueError("unexpected symlink in package: %s" % path.name)
                        if path.is_dir():
                            continue
                        if not path.is_file():
                            raise ValueError("nonregular package entry: %s" % path.name)
                        name = "graplica/" + path.relative_to(package).as_posix()
                        zi = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                        zi.create_system = 3
                        zi.external_attr = 0o100644 << 16
                        archive.writestr(zi, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
                        entry = tarfile.TarInfo(name)
                        entry.size = path.stat().st_size
                        entry.mode = 0o644
                        with path.open("rb") as content:
                            tar.addfile(entry, content)
        checksums = Path(staging) / "SHA256SUMS"
        checksums.write_bytes("".join(
            "%s  %s\n" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.name)
            for p in (zip_path, tar_path)).encode("ascii"))
        for path in (zip_path, tar_path, checksums):
            path.replace(output / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.package, args.output)
