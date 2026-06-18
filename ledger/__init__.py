"""resource-ledger: operate infrastructure from a git tree.

A managed resource is a directory under ``resources/<id>/`` carrying a
machine-readable ``INVENTORY.yaml`` plus a human/AI-readable contract,
runbook, and append-only journal. The operating loop is read-first,
check feasibility, act minimally, verify, write back.
"""

from ledger.feasibility import ChangeRequest, FeasibilityResult, check_feasibility
from ledger.inventory import Resource, load_inventory
from ledger.journal import append_entry

__all__ = [
    "ChangeRequest",
    "FeasibilityResult",
    "Resource",
    "append_entry",
    "check_feasibility",
    "load_inventory",
]

__version__ = "0.1.0"
