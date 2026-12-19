import pytest

from scientia.chat.generation import GENERATION_THREADS_ENV, _generation_threads
from scientia.chat.profiles import HardwareInfo

HARDWARE = HardwareInfo(total_ram_mib=8000, available_ram_mib=5000, cpu_count=6)


def test_threads_default_to_the_detected_cpu_count(monkeypatch):
    monkeypatch.delenv(GENERATION_THREADS_ENV, raising=False)

    assert _generation_threads(HARDWARE) == 6


def test_threads_can_be_overridden(monkeypatch):
    monkeypatch.setenv(GENERATION_THREADS_ENV, "3")

    assert _generation_threads(HARDWARE) == 3


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_invalid_threads_are_rejected(monkeypatch, value):
    monkeypatch.setenv(GENERATION_THREADS_ENV, value)

    with pytest.raises(ValueError, match=GENERATION_THREADS_ENV):
        _generation_threads(HARDWARE)
