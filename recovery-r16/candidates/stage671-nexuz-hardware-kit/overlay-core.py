#!/usr/bin/env python3
"""Overlay exact compiled core classes without jar(1) rewriting multi-release module descriptors."""
import copy
from pathlib import Path, PurePosixPath
import zipfile

def _unique(z):
    names=z.namelist()
    if len(names)!=len(set(names)):
        raise ValueError("duplicate JAR entry")
    return names

def _metadata(info):
    # CRC/sizes/offsets and ZIP data-descriptor flags are serialization-dependent.
    # Preserve the meaningful original metadata and all original uncompressed bytes.
    return (info.date_time,info.compress_type,info.comment,info.extra,
            info.create_system,info.create_version,info.extract_version,
            info.internal_attr,info.external_attr)

def overlay(source, destination, replacements):
    changes=dict(replacements)
    if not changes:
        raise ValueError("empty compiled class overlay")
    for n,b in changes.items():
        p=PurePosixPath(n)
        if p.is_absolute() or ".." in p.parts or n!=p.as_posix() or not n.endswith(".class") or not isinstance(b,bytes):
            raise ValueError("bad compiled class path "+n)
    with zipfile.ZipFile(source) as old:
        original=_unique(old)
        with zipfile.ZipFile(destination,"w") as new:
            new.comment=old.comment
            for entry in old.infolist():
                payload=changes.pop(entry.filename,None)
                if payload is None:payload=old.read(entry)
                cloned=copy.copy(entry)
                new.writestr(cloned,payload)
                # ZipFile supplies a Unix mode when the original attribute is zero.
                # It is central-directory metadata, so restore the exact original
                # value before the central directory is serialized on close.
                cloned.external_attr=entry.external_attr
            for name,data in sorted(changes.items()):
                entry=zipfile.ZipInfo(name)
                entry.compress_type=zipfile.ZIP_DEFLATED
                entry.create_system=3
                entry.external_attr=0o100644<<16
                new.writestr(entry,data)
        with zipfile.ZipFile(destination) as result:
            names=_unique(result)
            expected=original+sorted(set(replacements)-set(original))
            if names!=expected or result.comment!=old.comment:
                raise ValueError("overlay moved/lost original entries or comment")
            for name in original:
                if _metadata(result.getinfo(name))!=_metadata(old.getinfo(name)):
                    raise ValueError("original entry metadata changed: "+name)
                wanted=replacements[name] if name in replacements else old.read(name)
                if result.read(name)!=wanted:
                    raise ValueError("original/overlay entry byte mismatch: "+name)
            for name in replacements:
                if result.read(name)!=replacements[name]:
                    raise ValueError("compiled class byte mismatch: "+name)
            if result.testzip() is not None:
                raise ValueError("ZIP CRC validation failed")
    print("STAGE671_EXACT_ZIP_OVERLAY",len(original),len(replacements),len(set(replacements)-set(original)))

def main():
    source=Path("ready/powernukkitx.jar")
    root=Path("build-candidate/core")
    if any(p.is_symlink() for p in root.rglob("*")):
        raise ValueError("symlink in compiled overlay")
    replacements={p.relative_to(root).as_posix():p.read_bytes() for p in sorted(root.rglob("*.class")) if p.is_file()}
    destination=Path("build-candidate/production-candidate-core.jar")
    temporary=destination.with_suffix(".jar.tmp")
    if temporary.exists():raise ValueError("unexpected prior temporary output")
    try:
        overlay(source,temporary,replacements)
        temporary.replace(destination)
    finally:
        if temporary.exists():temporary.unlink()

if __name__=="__main__":
    main()
