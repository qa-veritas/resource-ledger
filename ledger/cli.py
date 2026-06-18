"""Command-line entrypoint for resource-ledger.

Subcommands:
    show <id>          print a resource's current capacity and services
    feasibility <id>   check whether a requested change fits
    journal <id>       append a change entry
    validate           validate every resource record in the tree
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ledger.feasibility import ChangeRequest, check_feasibility
from ledger.inventory import InventoryError, load_inventory
from ledger.journal import append_entry

DEFAULT_ROOT = Path("resources")


def _resource_dir(root: Path, resource_id: str) -> Path:
    return root / resource_id


def cmd_show(args: argparse.Namespace) -> int:
    resource = load_inventory(_resource_dir(args.root, args.id))
    print(f"resource: {resource.id}  ({resource.kind})")
    print(f"  vcpu:   {resource.vcpu_used}/{resource.vcpu_total} used  ({resource.vcpu_free} free)")
    print(f"  ram_mb: {resource.ram_mb_used}/{resource.ram_mb_total} used  ({resource.ram_mb_free} free)")
    print(f"  disk_gb:{resource.disk_gb_used}/{resource.disk_gb_total} used  ({resource.disk_gb_free} free)")
    if resource.services:
        print("  services:")
        for svc in resource.services:
            port = f":{svc.port}" if svc.port else ""
            print(f"    - {svc.name}{port}")
    if resource.mounts:
        print(f"  mounts: {', '.join(resource.mounts)}")
    return 0


def cmd_feasibility(args: argparse.Namespace) -> int:
    resource = load_inventory(_resource_dir(args.root, args.id))
    request = ChangeRequest(
        vcpu=args.vcpu, ram_mb=args.ram_mb, disk_gb=args.disk_gb, ports=args.port
    )
    result = check_feasibility(resource, request)

    print(f"resource: {resource.id}")
    print(
        f"request:  vcpu={request.vcpu} ram_mb={request.ram_mb} "
        f"disk_gb={request.disk_gb} ports={request.ports}"
    )
    print(f"RESULT:   {'FEASIBLE' if result.ok else 'NOT FEASIBLE'}")
    for reason in result.reasons:
        print(f"  - {reason}")
    if result.suggestions:
        print("suggestion:")
        for suggestion in result.suggestions:
            print(f"  - {suggestion}")
    return 0 if result.ok else 2


def cmd_journal(args: argparse.Namespace) -> int:
    path = append_entry(
        _resource_dir(args.root, args.id),
        what=args.what,
        why=args.why,
        verified=args.verified,
        rollback=args.rollback,
    )
    print(f"appended entry to {path}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    root: Path = args.root
    if not root.exists():
        print(f"no resources tree at {root}", file=sys.stderr)
        return 1
    failures = 0
    for inv in sorted(root.glob("*/INVENTORY.yaml")):
        try:
            resource = load_inventory(inv)
            print(f"ok    {resource.id}")
        except InventoryError as error:
            failures += 1
            print(f"FAIL  {inv.parent.name}: {error}")
    if failures:
        print(f"\n{failures} invalid record(s)", file=sys.stderr)
    return 1 if failures else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ledger", description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=DEFAULT_ROOT, help="resources tree root (default: resources/)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_show = sub.add_parser("show", help="print a resource's current state")
    p_show.add_argument("id")
    p_show.set_defaults(func=cmd_show)

    p_feas = sub.add_parser("feasibility", help="check whether a change fits")
    p_feas.add_argument("id")
    p_feas.add_argument("--vcpu", type=int, default=0)
    p_feas.add_argument("--ram-mb", type=int, default=0, dest="ram_mb")
    p_feas.add_argument("--disk-gb", type=int, default=0, dest="disk_gb")
    p_feas.add_argument("--port", type=int, action="append", default=[])
    p_feas.set_defaults(func=cmd_feasibility)

    p_journal = sub.add_parser("journal", help="append a change entry")
    p_journal.add_argument("id")
    p_journal.add_argument("--what", required=True)
    p_journal.add_argument("--why", required=True)
    p_journal.add_argument("--verified", required=True)
    p_journal.add_argument("--rollback", required=True)
    p_journal.set_defaults(func=cmd_journal)

    p_validate = sub.add_parser("validate", help="validate every resource record")
    p_validate.set_defaults(func=cmd_validate)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except InventoryError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
