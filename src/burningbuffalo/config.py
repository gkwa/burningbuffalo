import dataclasses
import pathlib
import tomllib

DEFAULT_PATH = pathlib.Path.home() / ".config" / "burningbuffalo" / "config.toml"


@dataclasses.dataclass(frozen=True)
class Settings:
    path: str = "/"
    check_interval_minutes: float = 15
    heartbeat_interval_hours: float = 24
    low_below_percent: float = 2.0
    ok_above_percent: float = 3.0
    state_store: str = "memory"
    state_file: str = str(
        pathlib.Path.home()
        / "Library"
        / "Application Support"
        / "burningbuffalo"
        / "state.json"
    )
    ntfy_server: str = "https://ntfy.sh"
    ntfy_topic: str = "burningbuffalo"


def load(path: pathlib.Path) -> Settings:
    if not path.exists():
        return Settings()
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    known = {field.name for field in dataclasses.fields(Settings)}
    unknown = set(data) - known
    if unknown:
        raise ValueError(f"unknown keys in {path}: {', '.join(sorted(unknown))}")
    settings = Settings(**data)
    validate(settings)
    return settings


def validate(settings: Settings) -> None:
    if settings.ok_above_percent < settings.low_below_percent:
        raise ValueError("ok_above_percent must not be below low_below_percent")
    if settings.state_store not in ("memory", "file"):
        raise ValueError("state_store must be memory or file")
    if settings.check_interval_minutes <= 0:
        raise ValueError("check_interval_minutes must be positive")
    if settings.heartbeat_interval_hours <= 0:
        raise ValueError("heartbeat_interval_hours must be positive")
