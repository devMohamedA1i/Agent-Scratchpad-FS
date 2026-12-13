# agent-scratchpad-fs

Scoped temporary workspace manager for agents with byte/file quotas, path confinement, TTL cleanup, and context-manager lifecycle.
Built with Python for agentic AI systems and MCP servers, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Agents that write scratch files leak disk and escape workspaces. This manager confines every path to a root and enforces byte/file quotas before writes land.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Write a scratch file:

```bash
agent-scratchpad-fs write notes.txt "remember this" --root ./scratch
agent-scratchpad-fs list --root ./scratch
```

3. Use as a context manager:

```python
with Scratchpad("./scratch", max_bytes=1_000_000) as pad:
    pad.write("draft.txt", "work in progress")
```

## Architecture

Writes resolve inside the root, check projected byte usage and file count, then write. Expired files are removed by mtime; exiting the context deletes the workspace.

## Usage

CLI commands: `write PATH CONTENT --root PATH [--max-bytes N]` and `list --root PATH`.

## License

Apache-2.0. See [LICENSE](LICENSE).
