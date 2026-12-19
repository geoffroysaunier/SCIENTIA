from scientia.chat.profiles import parse_physical_cores

HYPERTHREADED = "processor\t: 0\nsiblings\t: 16\ncpu cores\t: 8\nprocessor\t: 1\nsiblings\t: 16\n"


def test_hyperthreaded_cpu_reports_its_physical_cores():
    assert parse_physical_cores(HYPERTHREADED, 16) == 8


def test_cpu_without_hyperthreading_keeps_its_logical_count():
    assert parse_physical_cores("siblings\t: 4\ncpu cores\t: 4\n", 4) == 4


def test_missing_or_invalid_information_falls_back_to_logical():
    assert parse_physical_cores("", 12) == 12
    assert parse_physical_cores("siblings\t: x\ncpu cores\t: y\n", 12) == 12
    assert parse_physical_cores("siblings\t: 2\ncpu cores\t: 8\n", 12) == 12
