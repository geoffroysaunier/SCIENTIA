from pathlib import Path

from scientia.chat.profiles import ModelProfile
from scientia.core.config import AppConfig, default_config
from scientia.core.offline import OfflinePolicy, guard_network
from scientia.core.permissions import Permissions, check_permission


def generation_cache_dir(config: AppConfig | None = None) -> Path:
    return (config or default_config()).data_dir / "models" / "generation"


def generation_model_path(profile: ModelProfile, config: AppConfig | None = None) -> Path:
    return generation_cache_dir(config) / profile.key / profile.filename


def fetch_generation_model(
    profile: ModelProfile,
    config: AppConfig,
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "models:download")
    guard_network(policy, config)

    target_dir = generation_cache_dir(config) / profile.key
    target_dir.mkdir(parents=True, exist_ok=True)

    from huggingface_hub import hf_hub_download

    path = hf_hub_download(
        repo_id=profile.repo_id,
        filename=profile.filename,
        local_dir=str(target_dir),
    )

    return Path(path)
