# Journal — db-1

Append-only. Newest at the bottom.

## 2026-05-30 — Registered db-1 in the ledger

- **Why:** Bring the index node under read-first/write-back management.
- **Verified:** Inventory matches live `_cat/nodes` (8 vCPU, 32 GB, heap 8 GB).
- **Rollback:** N/A (record-only change).

## 2026-06-11 — Raised index heap 8G -> 16G

- **Why:** Query latency climbed under load; heap pressure visible in GC.
- **Verified:** Cluster green within 4m; `-Xmx16g` confirmed in `_cat/nodes`; prior container kept as fallback until green, then removed.
- **Rollback:** Recreate container with `-Xmx8g` from the kept fallback.
