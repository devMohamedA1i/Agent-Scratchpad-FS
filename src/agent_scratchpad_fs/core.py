"""Scoped temporary workspace with quotas and auto-cleanup."""

from __future__ import annotations

import shutil
import tempfile
import time
from pathlib import Path


class QuotaExceededError(RuntimeError):
    pass


class Scratchpad:
    def __init__(
        self, root=None, max_bytes=10_000_000, max_files=1000, ttl_seconds=3600.0, clock=time.time
    ):
        self.root = Path(root) if root else Path(tempfile.mkdtemp(prefix="agent-scratchpad-"))
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_bytes = int(max_bytes)
        self.max_files = int(max_files)
        self.ttl_seconds = float(ttl_seconds)
        self.clock = clock
        self.created_at = self.clock()

    def _resolve(self, relative):
        target = (self.root / str(relative)).resolve()
        if target != self.root and self.root not in target.parents:
            raise ValueError("path escapes the scratchpad")
        return target

    def _files(self):
        return [p for p in self.root.rglob("*") if p.is_file()]

    @property
    def total_bytes(self):
        return sum(p.stat().st_size for p in self._files())

    @property
    def file_count(self):
        return len(self._files())

    def write(self, relative, content):
        data = content.encode() if isinstance(content, str) else bytes(content)
        target = self._resolve(relative)
        existing_size = target.stat().st_size if target.exists() else 0
        if self.total_bytes - existing_size + len(data) > self.max_bytes:
            raise QuotaExceededError("scratchpad byte quota exceeded")
        if not target.exists() and self.file_count + 1 > self.max_files:
            raise QuotaExceededError("scratchpad file quota exceeded")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return {"path": str(target.relative_to(self.root)), "size": len(data)}

    def read(self, relative):
        target = self._resolve(relative)
        if not target.is_file():
            raise FileNotFoundError(relative)
        return target.read_bytes()

    def list_files(self):
        return [
            {"path": str(p.relative_to(self.root)), "size": p.stat().st_size}
            for p in sorted(self._files())
        ]

    def cleanup_expired(self, now=None):
        now = self.clock() if now is None else float(now)
        removed = []
        for path in self._files():
            if now - path.stat().st_mtime > self.ttl_seconds:
                path.unlink()
                removed.append(str(path.relative_to(self.root)))
        return removed

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)
        self.root.mkdir(parents=True, exist_ok=True)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.cleanup()
