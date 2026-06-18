"""Load and validate a resource's ``INVENTORY.yaml``.

The inventory is the authoritative, machine-readable truth about a
resource: its total and used capacity, the services running on it, the
ports they hold, and the mounts it exposes. Every other operation reads
this first.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


class InventoryError(ValueError):
    """Raised when an inventory file is missing required fields."""


@dataclass
class Service:
    """A service running on a resource and the port it holds."""

    name: str
    port: int | None = None


@dataclass
class Resource:
    """The authoritative state of one managed resource.

    Capacity is tracked as totals and used amounts; free capacity is
    derived, never stored, so it cannot drift out of sync.
    """

    id: str
    kind: str
    vcpu_total: int
    vcpu_used: int
    ram_mb_total: int
    ram_mb_used: int
    disk_gb_total: int
    disk_gb_used: int
    services: list[Service] = field(default_factory=list)
    mounts: list[str] = field(default_factory=list)
    notes: str = ""

    @property
    def vcpu_free(self) -> int:
        return self.vcpu_total - self.vcpu_used

    @property
    def ram_mb_free(self) -> int:
        return self.ram_mb_total - self.ram_mb_used

    @property
    def disk_gb_free(self) -> int:
        return self.disk_gb_total - self.disk_gb_used

    @property
    def ports_in_use(self) -> set[int]:
        return {s.port for s in self.services if s.port is not None}


_REQUIRED = (
    "id",
    "kind",
    "vcpu_total",
    "vcpu_used",
    "ram_mb_total",
    "ram_mb_used",
    "disk_gb_total",
    "disk_gb_used",
)


def _coerce_services(raw: Any) -> list[Service]:
    services: list[Service] = []
    for item in raw or []:
        if isinstance(item, dict):
            services.append(Service(name=item.get("name", "?"), port=item.get("port")))
        else:
            services.append(Service(name=str(item)))
    return services


def load_inventory(path: str | Path) -> Resource:
    """Load and validate an ``INVENTORY.yaml`` into a :class:`Resource`.

    Args:
        path: Path to the ``INVENTORY.yaml`` file, or to the resource
            directory containing it.

    Returns:
        The parsed, validated resource.

    Raises:
        InventoryError: If the file is missing or lacks required fields.
    """
    path = Path(path)
    if path.is_dir():
        path = path / "INVENTORY.yaml"
    if not path.exists():
        raise InventoryError(f"no inventory at {path}")

    data = yaml.safe_load(path.read_text()) or {}
    missing = [k for k in _REQUIRED if k not in data]
    if missing:
        raise InventoryError(f"{path}: missing required fields: {', '.join(missing)}")

    return Resource(
        id=str(data["id"]),
        kind=str(data["kind"]),
        vcpu_total=int(data["vcpu_total"]),
        vcpu_used=int(data["vcpu_used"]),
        ram_mb_total=int(data["ram_mb_total"]),
        ram_mb_used=int(data["ram_mb_used"]),
        disk_gb_total=int(data["disk_gb_total"]),
        disk_gb_used=int(data["disk_gb_used"]),
        services=_coerce_services(data.get("services")),
        mounts=list(data.get("mounts", [])),
        notes=str(data.get("notes", "")),
    )
