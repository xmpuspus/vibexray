"""Identify a scan by the relative paths and text the scanner actually read."""

import hashlib

from vibexray.walker import SourceFile


def source_digest(files: list[SourceFile]) -> str:
    digest = hashlib.sha256()
    for src in files:
        for value in (src.path, src.text):
            raw = value.encode("utf-8", "surrogateescape")
            digest.update(len(raw).to_bytes(8, "big"))
            digest.update(raw)
    return digest.hexdigest()
