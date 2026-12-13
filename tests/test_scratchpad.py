import os
import time

import pytest

from agent_scratchpad_fs import QuotaExceededError, Scratchpad
from agent_scratchpad_fs.cli import main


def test_write_read_list(tmp_path):
    pad = Scratchpad(tmp_path, max_bytes=100)
    pad.write("notes/todo.txt", "remember this")
    assert pad.read("notes/todo.txt") == b"remember this"
    assert pad.file_count == 1
    assert pad.list_files()[0]["path"] == "notes/todo.txt"


def test_quotas_and_traversal(tmp_path):
    pad = Scratchpad(tmp_path, max_bytes=5)
    with pytest.raises(QuotaExceededError):
        pad.write("a.txt", "too long")
    with pytest.raises(ValueError):
        pad.write("../escape.txt", "x")


def test_cleanup_expired(tmp_path):
    pad = Scratchpad(tmp_path, ttl_seconds=10, clock=lambda: 1000.0)
    pad.write("old.txt", "old")
    path = tmp_path / "old.txt"
    old = time.time() - 100
    os.utime(path, (old, old))
    assert pad.cleanup_expired(now=time.time()) == ["old.txt"]


def test_context_manager_cleans(tmp_path):
    with Scratchpad(tmp_path) as pad:
        pad.write("x.txt", "x")
    assert list(tmp_path.iterdir()) == []


def test_cli(tmp_path, capsys):
    assert main(["write", "a.txt", "hello", "--root", str(tmp_path)]) == 0
    assert '"total_bytes": 5' in capsys.readouterr().out
