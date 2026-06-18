import textwrap
from pathlib import Path

import pytest

from ledger.inventory import InventoryError, load_inventory


def _write(tmp_path: Path, body: str) -> Path:
    inv = tmp_path / "INVENTORY.yaml"
    inv.write_text(textwrap.dedent(body))
    return inv


def test_load_and_derive_free_capacity(tmp_path: Path):
    inv = _write(
        tmp_path,
        """
        id: x-1
        kind: node
        vcpu_total: 8
        vcpu_used: 5
        ram_mb_total: 16384
        ram_mb_used: 4096
        disk_gb_total: 200
        disk_gb_used: 50
        services:
          - {name: svc, port: 8080}
        """,
    )
    resource = load_inventory(inv)
    assert resource.vcpu_free == 3
    assert resource.ram_mb_free == 12288
    assert resource.disk_gb_free == 150
    assert resource.ports_in_use == {8080}


def test_directory_path_resolves_inventory(tmp_path: Path):
    _write(
        tmp_path,
        """
        id: x-1
        kind: node
        vcpu_total: 1
        vcpu_used: 0
        ram_mb_total: 1024
        ram_mb_used: 0
        disk_gb_total: 10
        disk_gb_used: 0
        """,
    )
    resource = load_inventory(tmp_path)
    assert resource.id == "x-1"


def test_missing_required_field_raises(tmp_path: Path):
    _write(tmp_path, "id: x-1\nkind: node\n")
    with pytest.raises(InventoryError):
        load_inventory(tmp_path)
