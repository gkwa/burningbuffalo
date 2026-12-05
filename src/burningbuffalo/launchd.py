import os
import pathlib
import plistlib

import burningbuffalo.plan

LABEL = "com.taylormonacelli.burningbuffalo"

Plan = list[burningbuffalo.plan.Step]
Run = burningbuffalo.plan.Run


class Launchd:
    name = "launchd"

    def __init__(self, program: list[str], home: pathlib.Path) -> None:
        self._program = program
        self._home = home
        self._domain = f"gui/{os.getuid()}"
        self._target = f"{self._domain}/{LABEL}"

    @property
    def path(self) -> pathlib.Path:
        return self._home / "Library" / "LaunchAgents" / f"{LABEL}.plist"

    def render(self) -> str:
        logs = self._home / "Library" / "Logs"
        definition = {
            "Label": LABEL,
            "ProgramArguments": self._program,
            "RunAtLoad": True,
            "KeepAlive": True,
            "ThrottleInterval": 60,
            "StandardErrorPath": str(logs / "burningbuffalo.stderr.log"),
            "StandardOutPath": str(logs / "burningbuffalo.stdout.log"),
        }
        return plistlib.dumps(definition).decode()

    def install(self) -> Plan:
        return [burningbuffalo.plan.Write(self.path, self.render())]

    def start(self) -> Plan:
        return [Run(("launchctl", "bootstrap", self._domain, str(self.path)))]

    def stop(self) -> Plan:
        return [Run(("launchctl", "bootout", self._target))]

    def restart(self) -> Plan:
        return [Run(("launchctl", "kickstart", "-k", self._target))]

    def status(self) -> Plan:
        return [Run(("launchctl", "print", self._target))]

    def uninstall(self) -> Plan:
        stop = Run(("launchctl", "bootout", self._target), check=False)
        return [stop, burningbuffalo.plan.Remove(self.path)]
