from scientia.core.events import EventBus


def test_event_bus_delivers_payload_to_subscriber():
    bus = EventBus()
    received = []

    bus.subscribe("document.imported", received.append)
    bus.publish("document.imported", {"path": "cours.pdf"})

    assert received == [{"path": "cours.pdf"}]
