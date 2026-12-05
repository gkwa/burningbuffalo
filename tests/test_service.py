import pathlib
import plistlib

import pytest

import burningbuffalo.launchd
import burningbuffalo.plan
import burningbuffalo.systemd

PROGRAM = ["/opt/my tools/burningbuffalo", "--config", "/home/a/c.toml"]
HOME = pathlib.Path("/home/a")


def test_launchd_plist_carries_program_and_logs() -> None:
    backend = burningbuffalo.launchd.Launchd(PROGRAM, HOME)
    definition = plistlib.loads(backend.render().encode())
    assert definition["ProgramArguments"] == PROGRAM
    assert definition["KeepAlive"] is True
    assert definition["StandardErrorPath"].startswith("/home/a/Library/Logs/")
    assert backend.path.parent == HOME / "Library" / "LaunchAgents"


def test_systemd_unit_quotes_paths_with_spaces() -> None:
    backend = burningbuffalo.systemd.Systemd(PROGRAM, HOME)
    unit = backend.render()
    assert 'ExecStart="/opt/my tools/burningbuffalo" "--config"' in unit
    assert "Restart=always" in unit
    assert backend.path == HOME / ".config/systemd/user/burningbuffalo.service"


def test_every_action_yields_steps() -> None:
    for backend in (
        burningbuffalo.launchd.Launchd(PROGRAM, HOME),
        burningbuffalo.systemd.Systemd(PROGRAM, HOME),
    ):
        for action in ("install", "start", "stop", "restart", "status", "uninstall"):
            assert getattr(backend, action)(), f"{backend.name} {action}"


def test_dry_run_writes_nothing(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    target = tmp_path / "unit"
    burningbuffalo.plan.execute([burningbuffalo.plan.Write(target, "x")], dry_run=True)
    assert not target.exists()
    assert capsys.readouterr().out == f"write {target}\n"
