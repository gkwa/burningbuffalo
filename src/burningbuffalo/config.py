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
        msg = f"unknown keys in {path}: {', '.join(sorted(unknown))}"
        raise ValueError(msg)
    settings = Settings(**data)
    validate(settings)
    return settings


def problems(settings: Settings) -> list[str]:
    found = []
    if settings.ok_above_percent < settings.low_below_percent:
        found.append("ok_above_percent must not be below low_below_percent")
    if settings.state_store not in {"memory", "file"}:
        found.append("state_store must be memory or file")
    if settings.check_interval_minutes <= 0:
        found.append("check_interval_minutes must be positive")
    if settings.heartbeat_interval_hours <= 0:
        found.append("heartbeat_interval_hours must be positive")
    if not settings.ntfy_server.startswith("https://"):
        found.append("ntfy_server must start with https://")
    return found


def validate(settings: Settings) -> None:
    found = problems(settings)
    if found:
        msg = "; ".join(found)
        raise ValueError(msg)
