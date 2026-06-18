# Runbook — db-1

Common operations. Always verify after, then update `INVENTORY.yaml`
and append to `JOURNAL.md`.

## Check health

```bash
curl -s http://<host>:9200/_cluster/health | python3 -m json.tool
curl -s "http://<host>:9200/_cat/nodes?h=heap.max,heap.percent,ram.max&v"
```

Verify: status is `green`; heap percent is sane; expected node count.

## Change index heap (requires container recreate)

Heap is set via the container env, so a running container cannot be
edited — recreate it. Rule: heap ≤ 50% of RAM, never > 31 GB.

1. Stop the current container.
2. Rename it as a rollback fallback (do not delete yet).
3. Start a new container with the new `-Xms/-Xmx`, same data volumes.
4. Wait for `green`, confirm `-Xmx`, then remove the fallback.

Verify: cluster returns to `green`; new heap reflected in `_cat/nodes`.

## Resize CPU/RAM (needs power cycle)

Graceful ACPI shutdown, change `vcpu`/`ram_mb`, power on. Never
hard-kill a data-bearing node.

Verify: node boots, service rejoins, data intact, health `green`.

## Take a snapshot (backup)

```bash
curl -X PUT "http://<host>:9200/_snapshot/fs/snap_$(date +%Y%m%d)?wait_for_completion=false"
```

Verify: snapshot state `SUCCESS` in the snapshot status endpoint.
