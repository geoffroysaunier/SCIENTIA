import pytest

from scientia.audit.log import list_audit_events, record_audit_event
from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_record_audit_event_stores_action_and_subject(config):
    event = record_audit_event(
        "document.import",
        "document:1",
        config=config,
        permissions=create_permissions("audit:write"),
    )

    events = list_audit_events(config=config)

    assert len(events) == 1
    assert events[0].id == event.id
    assert events[0].action == "document.import"
    assert events[0].subject == "document:1"


def test_record_audit_event_rejects_empty_action(config):
    with pytest.raises(ValueError):
        record_audit_event(
            "   ",
            "document:1",
            config=config,
            permissions=create_permissions("audit:write"),
        )


def test_record_audit_event_rejects_empty_subject(config):
    with pytest.raises(ValueError):
        record_audit_event(
            "document.import",
            "   ",
            config=config,
            permissions=create_permissions("audit:write"),
        )


def test_record_audit_event_requires_permission(config):
    with pytest.raises(PermissionDenied):
        record_audit_event("document.import", "document:1", config=config)
