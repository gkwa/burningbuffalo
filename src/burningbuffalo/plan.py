import dataclasses
import pathlib
import shlex

# Runs only fixed launchctl and systemctl argument lists, never a shell.
import subprocess  # ruff: ignore[suspicious-subprocess-import]
import sys


@dataclasses.dataclass(frozen=True)
class Write:
    path: pathlib.Path
    content: str

    def describe(self) -> str:
        return f"write {self.path}"

    def apply(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(self.content)


@dataclasses.dataclass(frozen=True)
class Remove:
    path: pathlib.Path

    def describe(self) -> str:
        return f"remove {self.path}"

    def apply(self) -> None:
        self.path.unlink(missing_ok=True)


@dataclasses.dataclass(frozen=True)
class Run:
    argv: tuple[str, ...]
    check: bool = True

    def describe(self) -> str:
        return shlex.join(self.argv)

    def apply(self) -> None:
        # ruff: ignore[subprocess-without-shell-equals-true]
        result = subprocess.run(self.argv, check=False)
        if self.check and result.returncode != 0:
            msg = f"{self.describe()} exited {result.returncode}"
            raise RuntimeError(msg)


Step = Write | Remove | Run


def execute(steps: list[Step], *, dry_run: bool) -> None:
    for step in steps:
        if dry_run:
            sys.stdout.write(step.describe() + "\n")
            continue
        step.apply()
