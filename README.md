# resource-ledger

[![ci](https://github.com/qa-veritas/resource-ledger/actions/workflows/ci.yml/badge.svg)](https://github.com/qa-veritas/resource-ledger/actions/workflows/ci.yml)

**Operate infrastructure from a git tree that AI agents read and
maintain.**

`resource-ledger` is a tiny convention plus a CLI for treating every
managed resource — a cluster, a node, a VM, a storage node — as a
version-controlled record with four files:

```
resources/<id>/
  INVENTORY.yaml   # machine-readable truth: capacity, services, ports, mounts
  CONTRACT.md      # the contract + guardrails an agent must obey
  RUNBOOK.md       # how to perform common operations, each with a verify step
  JOURNAL.md       # append-only log: what changed, why, verification, rollback
```

The operating loop is the whole point:

> **read first → check feasibility against recorded capacity → act
> minimally and reversibly → verify with an observable signal → write
> back inventory + journal → commit.**

An agent (or a human) asked to grow, reconfigure, or fix a resource
reads these files first, validates the request against recorded
capacity, acts, then writes back what changed so the next session
inherits the knowledge. Reality wins: if the file and the world
disagree, fix the file.

## Why this exists

Infrastructure knowledge usually lives in three bad places: someone's
head, a stale wiki, or the live system itself (which you have to log
into and poke to learn anything). All three lose to turnover and time.
A git tree of small, structured records is diffable, reviewable,
greppable, and — critically — something an agent can read before it
touches anything.

The feasibility check is the part that earns its keep. "Add a service
on port 9200" should return *"port taken, here's what's free"* instead
of a silent collision. "Raise heap to 24 GB" should return *"that
violates heap ≤ 50% of RAM on a 32 GB node"* instead of an OOM at 2 AM.

## Install

```bash
pip install -e .
# or, no install:
python -m ledger --help
```

Requires Python 3.10+. Runtime dependency: `pyyaml`.

## Use

```bash
# Show a resource's current state
ledger show db-1

# Check whether a change fits BEFORE acting
ledger feasibility db-1 --vcpu 2 --ram-mb 8192 --disk-gb 50 --port 9201

# Append a change to the journal (and bump inventory)
ledger journal db-1 \
  --what "Raised index heap 8G -> 16G" \
  --why "Query latency under load" \
  --verified "cluster green within 4m; -Xmx16g confirmed" \
  --rollback "recreate with -Xmx8g; prior container kept until green"

# Validate that every resource record is well-formed
ledger validate
```

## Example: a feasibility check that says no

```
$ ledger feasibility db-1 --ram-mb 40960 --port 9200
resource: db-1
request:  ram_mb=40960  ports=[9200]
RESULT:   NOT FEASIBLE
  - ram_mb: requested 40960, free 24576 (total 32768, used 8192)
  - port 9200: already bound by service 'index'
suggestion:
  - reduce ram_mb to <= 24576, or move the workload to a larger node
  - choose a free port (free: 9201, 9202, 9300)
```

This is the difference between an agent that forces a change and one
that reasons about whether the change is safe.

## Layout

```
resource-ledger/
  ledger/
    __init__.py
    inventory.py      # load/validate INVENTORY.yaml; capacity model
    feasibility.py    # check a ChangeRequest against recorded capacity
    journal.py        # append-only JOURNAL.md writer
    cli.py            # show / feasibility / journal / validate
  resources/
    db-1/             # worked example: a search/index node
    edge-1/           # worked example: a load-balancer/proxy node
  examples/
    prompts.md        # prompts that drive an agent through the loop
  tests/
    test_feasibility.py
    test_inventory.py
  AGENTS.md           # the global contract every agent reads first
  pyproject.toml
  requirements.txt
  LICENSE
```

## Roadmap

- `ledger diff` — reconcile recorded inventory against a live snapshot
  and propose the file edits to make reality and the record agree.
- `ledger plan` — dry-run a multi-step change and show the journal
  entries it *would* write.
- Pluggable capacity validators (per-resource rules of thumb, e.g.
  heap ≤ 50% RAM for index nodes).
- A read-only MCP/agent adapter so an assistant can query the ledger
  without shell access.

## License

MIT. See [LICENSE](LICENSE).
