"""CLI for agent-scratchpad-fs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Scratchpad


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-scratchpad-fs", description="Demo a quota-limited agent scratchpad."
    )
    sub = p.add_subparsers(dest="command", required=True)
    write = sub.add_parser("write", help="write a scratch file and print usage")
    write.add_argument("path")
    write.add_argument("content")
    write.add_argument("--root", type=Path, required=True)
    write.add_argument("--max-bytes", type=int, default=10_000_000)
    lst = sub.add_parser("list", help="list scratch files")
    lst.add_argument("--root", type=Path, required=True)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        pad = Scratchpad(args.root, max_bytes=getattr(args, "max_bytes", 10_000_000))
        if args.command == "write":
            result = pad.write(args.path, args.content)
            print(
                json.dumps(
                    {"result": result, "total_bytes": pad.total_bytes, "files": pad.file_count}
                )
            )
            return 0
        print(json.dumps(pad.list_files(), indent=2))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
