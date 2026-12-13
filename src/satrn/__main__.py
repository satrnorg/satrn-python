"""Command-line entry point for the SATRN public API."""

import argparse
import json
import sys
from collections.abc import Sequence

from . import Client, SATRNError


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="satrn")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("stats", help="Read dashboard statistics.")
    feed = commands.add_parser("feed", help="Read the observation feed.")
    feed.add_argument("--limit", type=int, default=12, help="Record limit (1–50).")
    args = parser.parse_args(argv)
    client = Client()
    try:
        data = client.get_stats() if args.command == "stats" else client.get_feed(args.limit)
    except ValueError as exc:
        parser.error(str(exc))
    except SATRNError as exc:
        print(f"satrn: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
