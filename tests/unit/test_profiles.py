from scientia.chat.profiles import (
    PROFILES,
    HardwareInfo,
    ModelProfile,
    detect_hardware,
    parse_meminfo,
    recommend_profile,
)

MEMINFO = """MemTotal:        2897000 kB
MemFree:          900000 kB
MemAvailable:    2047000 kB
Buffers:           10000 kB
"""


def test_parse_meminfo_returns_total_and_available_in_mib():
    assert parse_meminfo(MEMINFO) == (2829, 1999)


def test_parse_meminfo_falls_back_to_free_memory():
    assert parse_meminfo("MemTotal: 2048000 kB\nMemFree: 1024000 kB\n") == (2000, 1000)


def test_parse_meminfo_rejects_unusable_text():
    assert parse_meminfo("n'importe quoi") is None


def test_detect_hardware_reads_the_given_meminfo_file(tmp_path):
    path = tmp_path / "meminfo"
    path.write_text(MEMINFO, encoding="utf-8")

    hardware = detect_hardware(path)

    assert hardware.total_ram_mib == 2829
    assert hardware.available_ram_mib == 1999
    assert hardware.cpu_count >= 1


def test_detect_hardware_survives_a_missing_meminfo_file(tmp_path):
    hardware = detect_hardware(tmp_path / "absent")

    assert hardware.cpu_count >= 1
    assert hardware.available_ram_mib <= hardware.total_ram_mib


def test_recommend_nothing_when_memory_is_too_low():
    assert recommend_profile(HardwareInfo(2829, 1999, 16)) is None
    assert recommend_profile(HardwareInfo(0, 0, 1)) is None


def test_recommend_the_largest_profile_that_fits():
    assert recommend_profile(HardwareInfo(4096, 2500, 8)).key == "qwen2.5-1.5b"
    assert recommend_profile(HardwareInfo(16384, 12000, 16)).key == "qwen2.5-3b"


def test_recommend_uses_custom_profiles():
    big = ModelProfile("grand", "depot/grand", "grand.gguf", 20000, 8192)

    assert recommend_profile(HardwareInfo(32768, 25000, 16), PROFILES + (big,)) == big
