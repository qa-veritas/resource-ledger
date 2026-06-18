"""Check a requested change against a resource's recorded capacity.

This is the part of the loop that earns its keep: instead of forcing a
change and discovering the collision at runtime, an agent asks "does
this fit?" and gets back a yes/no with the exact shortfall and a
concrete suggestion.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ledger.inventory import Resource


@dataclass
class ChangeRequest:
    """A requested allocation against a resource.

    All fields are additive demands on free capacity. ``ports`` are the
    ports a new service wants to bind.
    """

    vcpu: int = 0
    ram_mb: int = 0
    disk_gb: int = 0
    ports: list[int] = field(default_factory=list)


@dataclass
class FeasibilityResult:
    """The verdict for a change request.

    ``ok`` is the bottom line. ``reasons`` explains every shortfall;
    ``suggestions`` proposes the smallest change that would make the
    request fit.
    """

    ok: bool
    reasons: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.ok


def check_feasibility(resource: Resource, request: ChangeRequest) -> FeasibilityResult:
    """Decide whether ``request`` fits within ``resource``'s free capacity.

    Args:
        resource: The target resource, loaded from its inventory.
        request: The allocation being requested.

    Returns:
        A :class:`FeasibilityResult` with the verdict, the reasons for
        any shortfall, and concrete suggestions to make it fit.
    """
    reasons: list[str] = []
    suggestions: list[str] = []

    if request.vcpu > resource.vcpu_free:
        reasons.append(
            f"vcpu: requested {request.vcpu}, free {resource.vcpu_free} "
            f"(total {resource.vcpu_total}, used {resource.vcpu_used})"
        )
        suggestions.append(f"reduce vcpu to <= {resource.vcpu_free}, or use a larger node")

    if request.ram_mb > resource.ram_mb_free:
        reasons.append(
            f"ram_mb: requested {request.ram_mb}, free {resource.ram_mb_free} "
            f"(total {resource.ram_mb_total}, used {resource.ram_mb_used})"
        )
        suggestions.append(
            f"reduce ram_mb to <= {resource.ram_mb_free}, or move the workload to a larger node"
        )

    if request.disk_gb > resource.disk_gb_free:
        reasons.append(
            f"disk_gb: requested {request.disk_gb}, free {resource.disk_gb_free} "
            f"(total {resource.disk_gb_total}, used {resource.disk_gb_used})"
        )
        suggestions.append(
            f"reclaim space or reduce disk_gb to <= {resource.disk_gb_free}"
        )

    in_use = resource.ports_in_use
    for port in request.ports:
        if port in in_use:
            owner = next(
                (s.name for s in resource.services if s.port == port), "unknown"
            )
            reasons.append(f"port {port}: already bound by service '{owner}'")

    if any(p in in_use for p in request.ports):
        free_hint = _suggest_free_ports(in_use)
        suggestions.append(f"choose a free port (e.g. {free_hint})")

    return FeasibilityResult(ok=not reasons, reasons=reasons, suggestions=suggestions)


def _suggest_free_ports(in_use: set[int], start: int = 9200, count: int = 3) -> str:
    free: list[int] = []
    candidate = start
    while len(free) < count and candidate < start + 1000:
        if candidate not in in_use:
            free.append(candidate)
        candidate += 1
    return ", ".join(str(p) for p in free)
