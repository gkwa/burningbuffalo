import pathlib
import shutil
import sys
import typing

import burningbuffalo.launchd
import burningbuffalo.plan
import burningbuffalo.systemd

ACTIONS = ("install", "start", "stop", "restart", "status", "uninstall")
BACKENDS = {
    "launchd": burningbuffalo.launchd.Launchd,
    "systemd": burningbuffalo.systemd.Systemd,
}


class Backend(typing.Protocol):
    name: str

    def install(self) -> list[burningbuffalo.plan.Step]: ...
    def start(self) -> list[burningbuffalo.plan.Step]: ...
    def stop(self) -> list[burningbuffalo.plan.Step]: ...
    def restart(self) -> list[burningbuffalo.plan.Step]: ...
    def status(self) -> list[burningbuffalo.plan.Step]: ...
    def uninstall(self) -> list[burningbuffalo.plan.Step]: ...


def detect() -> str:
    if sys.platform == "darwin":
        return "launchd"
    if sys.platform.startswith("linux"):
        return "systemd"
    msg = (
        f"no service backend for {sys.platform}; "
        "run burningbuffalo in the foreground under your own supervisor"
    )
    raise RuntimeError(msg)


def program(config: pathlib.Path) -> list[str]:
    found = shutil.which("burningbuffalo")
    binary = found or str(pathlib.Path(sys.argv[0]).absolute())
    return [binary, "--config", str(config.expanduser().absolute())]


def make(name: str | None, config: pathlib.Path) -> Backend:
    chosen = name or detect()
    return BACKENDS[chosen](program(config), pathlib.Path.home())


def perform(backend: Backend, action: str, *, dry_run: bool) -> None:
    steps = getattr(backend, action)()
    burningbuffalo.plan.execute(steps, dry_run=dry_run)
