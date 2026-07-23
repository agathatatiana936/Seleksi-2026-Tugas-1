from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .bootstrap import bootstrap_database
from .config import load_settings
from .loader import load_data
from .schema import apply_schema
from .verifier import verify_database

def _add_data_dir_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--data-dir", type=Path, default=None, help="Override folder processed JSON. Default berasal dari DATA_DIR pada .env.")

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create, load, and verify the MariaDB concert database.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    bootstrap_parser = subparsers.add_parser("bootstrap", help="Create database and application user.")
    _add_data_dir_argument(bootstrap_parser)

    schema_parser = subparsers.add_parser("schema", help="Create tables, constraints, triggers, and views.")
    _add_data_dir_argument(schema_parser)
    schema_parser.add_argument("--reset", action="store_true", help="Drop the existing domain schema before recreating it.")

    load_parser = subparsers.add_parser("load", help="Load processed scraping JSON.")
    _add_data_dir_argument(load_parser)
    load_parser.add_argument("--clear", action="store_true", help="Delete existing domain rows before loading.")

    verify_parser = subparsers.add_parser("verify", help="Verify counts, foreign keys, triggers, and joins.")
    _add_data_dir_argument(verify_parser)
    verify_parser.add_argument("--allow-extra-rows", action="store_true", help="Do not fail when database counts exceed source counts.")

    all_parser = subparsers.add_parser("all", help="Run bootstrap, schema, load, and verification.")
    _add_data_dir_argument(all_parser)
    all_parser.add_argument("--reset", action="store_true", help="Drop and recreate the domain schema.")
    all_parser.add_argument("--clear", action="store_true", help="Delete rows before loading when schema is not reset.")
    all_parser.add_argument("--skip-bootstrap", action="store_true", help="Skip database/user creation.")

    return parser

def _print_json(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))

def run(args: argparse.Namespace) -> int:
    settings = load_settings(data_dir_override=args.data_dir,)

    if args.command == "bootstrap":
        bootstrap_database(settings)
        print("[OK] Database dan application user tersedia.")
        return 0

    if args.command == "schema":
        report = apply_schema(
            settings,
            reset=args.reset,
        )
        print("[OK] Schema, constraints, triggers, dan views tersedia.")
        _print_json(report)
        return 0

    if args.command == "load":
        report = load_data(
            settings,
            clear_existing=args.clear,
        )
        print("[OK] Data scraping telah dimuat.")
        _print_json(report)
        return 0

    if args.command == "verify":
        report = verify_database(
            settings,
            strict_counts=not args.allow_extra_rows,
        )
        print("[OK] Verifikasi database lulus.")
        _print_json(report)
        return 0

    if args.command == "all":
        if not args.skip_bootstrap:
            bootstrap_database(settings)
            print("[1/4] Bootstrap database selesai.")
        else:
            print("[1/4] Bootstrap dilewati.")

        schema_report = apply_schema(settings, reset=args.reset)
        print("[2/4] Schema selesai.")

        load_report = load_data(settings, clear_existing=(args.clear and not args.reset))
        print("[3/4] Loading data selesai.")

        verify_report = verify_database(settings, strict_counts=True)
        print("[4/4] Verifikasi selesai.")

        _print_json(
            {
                "schema": schema_report,
                "load": load_report,
                "verify": verify_report,
            }
        )
        return 0

    raise ValueError(f"Command tidak didukung: {args.command}")

def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        exit_code = run(args)
    except KeyboardInterrupt:
        print("\n[DIBATALKAN] Proses dihentikan.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as exc:
        print(
            f"\n[GAGAL] {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    raise SystemExit(exit_code)

if __name__ == "__main__":
    main()
