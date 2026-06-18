# Runbook — edge-1

Always verify after, then update `INVENTORY.yaml` and `JOURNAL.md`.

## Add a proxied hostname

1. Add a server block routing `<name>` to `http://<backend>:<port>`.
2. Test the config; only reload if the test passes.

```bash
# add server block to the proxy config, then:
proxy -t && systemctl reload proxy
```

Verify: config test passes; `<name>` resolves and returns the backend's
response (not a 502).

## Remove a route

Delete the server block, test, reload. Verify the hostname no longer
resolves to a backend.
