import enum
import json
import logging
import pathlib
import typing

log = logging.getLogger(__name__)


class State(enum.StrEnum):
    OK = "ok"
    LOW = "low"


class Store(typing.Protocol):
    def load(self) -> State: ...

    def save(self, state: State) -> None: ...


class MemoryStore:
    def __init__(self) -> None:
        self._state = State.OK

    def load(self) -> State:
        return self._state

    def save(self, state: State) -> None:
        self._state = state


class FileStore:
    """Keeps the state in memory too, so a failed write never repeats an alert
    while the process is alive."""

    def __init__(self, path: pathlib.Path) -> None:
        self._path = path
        self._state = self._read()

    def _read(self) -> State:
        try:
            data = json.loads(self._path.read_text())
            return State(data["state"])
        except FileNotFoundError:
            return State.OK
        except (OSError, ValueError, KeyError) as error:
            log.warning("ignoring unreadable state file %s: %s", self._path, error)
            return State.OK

    def load(self) -> State:
        return self._state

    def save(self, state: State) -> None:
        self._state = state
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps({"state": state.value}) + "\n")
        except OSError as error:
            log.warning("could not write state file %s: %s", self._path, error)


def make(kind: str, path: str) -> Store:
    if kind == "file":
        return FileStore(pathlib.Path(path))
    return MemoryStore()
