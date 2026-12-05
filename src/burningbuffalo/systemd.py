import pathlib

import burningbuffalo.plan

UNIT = "burningbuffalo.service"

Plan = list[burningbuffalo.plan.Step]
Run = burningbuffalo.plan.Run


def quote(argument: str) -> str:
    escaped = argument.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def systemctl(*args: str, check: bool = True) -> Run:
    return Run(("systemctl", "--user", *args), check=check)


class Systemd:
    name = "systemd"

    def __init__(self, program: list[str], home: pathlib.Path) -> None:
        self._program = program
        self._home = home
        self._unit = UNIT

    @property
    def path(self) -> pathlib.Path:
        return self._home / ".config" / "systemd" / "user" / UNIT

    def render(self) -> str:
        command = " ".join(quote(argument) for argument in self._program)
        return (
            "[Unit]\n"
            "Description=Notify once through ntfy when free disk space runs low\n"
            "\n"
            "[Service]\n"
            f"ExecStart={command}\n"
            "Restart=always\n"
            "RestartSec=60\n"
            "\n"
            "[Install]\n"
            "WantedBy=default.target\n"
        )

    def install(self) -> Plan:
        return [
            burningbuffalo.plan.Write(self.path, self.render()),
            systemctl("daemon-reload"),
        ]

    def start(self) -> Plan:
        return [systemctl("enable", "--now", self._unit)]

    def stop(self) -> Plan:
        return [systemctl("disable", "--now", self._unit)]

    def restart(self) -> Plan:
        return [systemctl("restart", self._unit)]

    def status(self) -> Plan:
        return [systemctl("status", self._unit, check=False)]

    def uninstall(self) -> Plan:
        return [
            systemctl("disable", "--now", self._unit, check=False),
            burningbuffalo.plan.Remove(self.path),
            systemctl("daemon-reload"),
        ]
