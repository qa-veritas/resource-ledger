# Global agent contract

You are operating on real infrastructure described in this repository.
Treat every file here as the source of truth and keep it that way.

## Prime directive (every session, before any change)

1. **Read first.** Locate the target under `resources/<id>/` and read
   `INVENTORY.yaml`, `CONTRACT.md`, and the tail of `JOURNAL.md`.
2. **Check feasibility.** Validate the request against recorded capacity
   (free vCPU/RAM/disk, free ports, services, mounts) — use
   `ledger feasibility <id> ...`. If it does not fit, say so and
   recommend what to change instead of forcing it.
3. **Act minimally.** Make the smallest change that satisfies the
   request. Prefer reversible steps; keep a rollback path.
4. **Verify.** Confirm the change with an observable check (health
   endpoint, port listening, service status, reconverged count).
5. **Write back.** Update `INVENTORY.yaml` to the new reality and append
   a dated `JOURNAL.md` entry (what, why, verification, rollback) via
   `ledger journal <id> ...`. Commit.

## Guardrails

- Never destroy data. Respect each resource's `CONTRACT.md`.
- Stay scoped to the named resource. Do not touch dependencies without
  explicit instruction.
- Destructive or downtime-causing actions require explicit human
  approval and a graceful path.

## Conventions

- `INVENTORY.yaml` is authoritative and machine-readable. If reality and
  the file disagree, reality wins — fix the file.
- `JOURNAL.md` is append-only. Never rewrite history; add an entry.
- Credentials never live in this repo. Reference where they come from
  (env vars, a secret store) by name only.
