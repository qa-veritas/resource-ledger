# Example prompts

Prompts that drive an agent through the read → feasibility → act →
verify → write-back loop. They assume the agent can run the `ledger`
CLI and read the resource tree.

## Feasibility before action

> Add a service that needs 2 vCPU, 8 GB RAM, 50 GB disk and binds port
> 9201 to resource `db-1`. Read its inventory and contract first, run a
> feasibility check, and only proceed if it fits. If it doesn't, tell me
> the smallest change that would make it fit.

## A change that should be refused

> Raise the index heap on `db-1` to 24 GB. Check it against the contract
> (heap ≤ 50% of RAM, ≤ 31 GB) and the recorded RAM before doing
> anything.

## Full loop with write-back

> Raise the index heap on `db-1` from 8 GB to 16 GB. Follow the runbook,
> verify the cluster returns to green, then append a journal entry and
> update the inventory to reflect the new heap.

## Reconcile drift

> The live node `db-1` reports 12 vCPU but the inventory says 8.
> Reconcile: live reality wins. Update the inventory and journal the
> correction with the timestamp you observed it.

## Add a route on the proxy

> Add a hostname `search.example.internal` on `edge-1` routing to the
> index service on `db-1:9200`. Confirm the backend is reachable, test
> the config before reload, verify the route returns the backend, then
> journal it.
