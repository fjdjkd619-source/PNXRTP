"""Restore the exact bench pack from base sources and a text-only overlay."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(name):
    path = PurePosixPath(name)
    if not name or path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Unsafe archive path: {name!r}")
    return path


def restore(source, destination, bundle):
    manifest = json.loads((bundle / "pack-manifest.json").read_text())
    if destination.exists():
        raise ValueError("Destination exists; choose a NEW scratch directory.")
    expected = manifest["files"]
    if source.is_dir():
        # A Git checkout can contain tools/docs not present in the deployed pack.
        files = {}
        for name in expected:
            path = source / safe_path(name)
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Missing regular source file: {name}")
            files[name] = path.read_bytes()
    else:
        if sha(source.read_bytes()) != manifest["source_archive_sha256"]:
            raise ValueError("Source ZIP checksum mismatch; restore the pinned original ZIP.")
        files = read_archive(source, manifest["source_prefix"])
    if set(files) != set(expected):
        raise ValueError("Source file inventory mismatch")
    for name, record in expected.items():
        safe_path(name)
        if sha(files[name]) != record["before"]:
            raise ValueError(f"Source mismatch: {name}")
        if record["before"] != record["after"]:
            files[name] = (bundle / "pack-overlay" / name).read_bytes()
        if sha(files[name]) != record["after"]:
            raise ValueError(f"Overlay mismatch: {name}")
    # All inputs are validated before creating the output.
    destination.mkdir(parents=True)
    for name, data in files.items():
        target = destination / safe_path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return len(files)


def read_archive(source, prefix):
    with zipfile.ZipFile(source) as archive:
        files = {}
        for entry in archive.infolist():
            if entry.is_dir():
                continue
            if not entry.filename.startswith(prefix):
                raise ValueError("Unexpected archive root")
            name = entry.filename[len(prefix):]
            safe_path(name)
            if name in files or (entry.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Duplicate path or symlink")
            files[name] = archive.read(entry)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    args = parser.parse_args()
    count = restore(args.source, args.destination, Path(__file__).resolve().parent)
    print(f"PASS exact restored pack: {count} files; every SHA256 matches manifest")


if __name__ == "__main__":
    main()
