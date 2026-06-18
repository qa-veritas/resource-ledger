# Contract — edge-1 (edge proxy / load balancer)

## Purpose

Routes external hostnames to internal backend services. Stateless; the
only durable state is the routing config under `/etc/proxy`.

## Guardrails

- A config change must pass a config test before reload; never reload an
  invalid config.
- Adding a route must not collide with an existing `server_name`.
- Do not point a route at a backend without confirming the backend is
  reachable.

## On disagreement

If the live proxy config and the inventory's service list disagree, the
live config wins. Reconcile the file and journal the correction.
