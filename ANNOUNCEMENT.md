# LinkedIn announcement — resource-ledger

Infrastructure knowledge lives in three bad places: someone's head, a
stale wiki, or the live system itself. All three lose to turnover and
time.

So I built `resource-ledger` — a tiny convention for operating
infrastructure from a git tree. Every managed resource (a cluster, a
node, a VM, a storage node) carries four files:

- `INVENTORY.yaml` — the machine-readable truth: capacity, services,
  ports, mounts
- `CONTRACT.md` — the guardrails an agent must obey
- `RUNBOOK.md` — how to do common ops, each with a verify step
- `JOURNAL.md` — append-only: what changed, why, how it was verified,
  the rollback path

The loop is the whole idea: **read first → check feasibility against
recorded capacity → act minimally and reversibly → verify with an
observable signal → write back → commit.** The next session — human or
agent — inherits the knowledge instead of rediscovering it.

The feasibility check is the part that earns its keep. "Add a service
on port 9200" returns *"port taken, here's what's free"* instead of a
silent collision. "Raise heap to 24 GB" returns *"that violates heap ≤
50% of RAM on a 32 GB node"* instead of an OOM at 2 AM.

It's small on purpose — a Python CLI and a directory convention. MIT
licensed.

Repo: github.com/qa-veritas/resource-ledger

What does your team use as the source of truth for "what is this
resource and what's safe to do to it"? Curious how others avoid the
stale-wiki failure mode.

#infrastructure #platformengineering #sre #aiengineering
