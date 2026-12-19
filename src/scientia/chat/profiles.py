import os
from dataclasses import dataclass
from pathlib import Path

MEMINFO_PATH = Path("/proc/meminfo")
CPUINFO_PATH = Path("/proc/cpuinfo")
_MIB = 1024 * 1024


@dataclass(frozen=True)
class HardwareInfo:
    total_ram_mib: int
    available_ram_mib: int
    cpu_count: int
    physical_cores: int = 0


@dataclass(frozen=True)
class ModelProfile:
    key: str
    repo_id: str
    filename: str
    min_available_mib: int
    context_tokens: int


PROFILES: tuple[ModelProfile, ...] = (
    ModelProfile(
        key="qwen2.5-1.5b",
        repo_id="Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        filename="qwen2.5-1.5b-instruct-q4_k_m.gguf",
        min_available_mib=2300,
        context_tokens=4096,
    ),
    ModelProfile(
        key="qwen2.5-3b",
        repo_id="Qwen/Qwen2.5-3B-Instruct-GGUF",
        filename="qwen2.5-3b-instruct-q4_k_m.gguf",
        min_available_mib=4000,
        context_tokens=4096,
    ),
)


def parse_meminfo(text: str) -> tuple[int, int] | None:
    values: dict[str, int] = {}

    for line in text.splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()

        if parts and parts[0].isdigit():
            values[key.strip()] = int(parts[0])

    if "MemTotal" not in values:
        return None

    available = values.get("MemAvailable", values.get("MemFree", 0))

    return values["MemTotal"] // 1024, available // 1024


def parse_physical_cores(cpuinfo: str, logical: int) -> int:
    values: dict[str, int] = {}

    for line in cpuinfo.splitlines():
        key, _, rest = line.partition(":")
        key = key.strip()

        if key in ("siblings", "cpu cores") and key not in values and rest.strip().isdigit():
            values[key] = int(rest)

    siblings = values.get("siblings", 0)
    cores = values.get("cpu cores", 0)

    if cores < 1 or siblings < cores:
        return logical

    return max(1, logical * cores // siblings)


def detect_physical_cores(logical: int, cpuinfo_path: Path = CPUINFO_PATH) -> int:
    if not cpuinfo_path.is_file():
        return logical

    return parse_physical_cores(cpuinfo_path.read_text(encoding="utf-8"), logical)


def detect_hardware(
    meminfo_path: Path = MEMINFO_PATH,
    cpuinfo_path: Path = CPUINFO_PATH,
) -> HardwareInfo:
    cpu_count = os.cpu_count() or 1
    physical = detect_physical_cores(cpu_count, cpuinfo_path)

    if meminfo_path.is_file():
        parsed = parse_meminfo(meminfo_path.read_text(encoding="utf-8"))

        if parsed is not None:
            return HardwareInfo(parsed[0], parsed[1], cpu_count, physical)

    try:
        total = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // _MIB
    except (AttributeError, ValueError, OSError):
        total = 0

    return HardwareInfo(total, total // 2, cpu_count, physical)


def recommend_profile(
    hardware: HardwareInfo,
    profiles: tuple[ModelProfile, ...] = PROFILES,
) -> ModelProfile | None:
    fitting = [
        profile
        for profile in profiles
        if profile.min_available_mib <= hardware.available_ram_mib
    ]

    return max(fitting, key=lambda profile: profile.min_available_mib, default=None)
