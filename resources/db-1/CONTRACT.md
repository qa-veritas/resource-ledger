# Contract — db-1 (search/index node)

## Purpose

A data-bearing search/index node. It holds the primary index and its
snapshots. Availability matters; data integrity matters more.

## Guardrails

- **Never** delete `/data/index` or its volumes. Never delete this
  resource while marked data-bearing.
- Heap is set via container env, so changing it requires a container
  recreate, not an edit. Rule: heap ≤ 50% of RAM, never > 31 GB.
- Resizing CPU/RAM needs a graceful (ACPI) shutdown, never a hard kill.
- Keep shard count low relative to heap.

## Feasibility rules of thumb

- A new service must fit free vCPU/RAM/disk and claim a free port.
- A heap raise must satisfy the heap rule against `ram_mb_total`.

## On disagreement

If the inventory and the live node disagree, the live node wins. Update
`INVENTORY.yaml` and note the correction in `JOURNAL.md`.
