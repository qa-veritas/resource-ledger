from ledger.feasibility import ChangeRequest, check_feasibility
from ledger.inventory import Resource, Service


def _resource() -> Resource:
    return Resource(
        id="db-1",
        kind="search-index-node",
        vcpu_total=8,
        vcpu_used=4,
        ram_mb_total=32768,
        ram_mb_used=8192,
        disk_gb_total=500,
        disk_gb_used=430,
        services=[Service("index", 9200), Service("index-transport", 9300)],
    )


def test_fitting_request_is_feasible():
    result = check_feasibility(_resource(), ChangeRequest(vcpu=2, ram_mb=8192, disk_gb=50, ports=[9201]))
    assert result.ok
    assert result.reasons == []


def test_ram_shortfall_is_reported_with_numbers():
    result = check_feasibility(_resource(), ChangeRequest(ram_mb=40960))
    assert not result.ok
    assert any("ram_mb" in reason and "24576" in reason for reason in result.reasons)


def test_taken_port_names_the_owner():
    result = check_feasibility(_resource(), ChangeRequest(ports=[9200]))
    assert not result.ok
    assert any("9200" in reason and "index" in reason for reason in result.reasons)
    assert result.suggestions


def test_disk_shortfall():
    result = check_feasibility(_resource(), ChangeRequest(disk_gb=100))
    assert not result.ok
    assert any("disk_gb" in reason for reason in result.reasons)


def test_result_is_truthy_when_ok():
    assert bool(check_feasibility(_resource(), ChangeRequest(vcpu=1)))
    assert not bool(check_feasibility(_resource(), ChangeRequest(vcpu=99)))
