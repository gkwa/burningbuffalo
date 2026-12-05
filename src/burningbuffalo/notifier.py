import dataclasses
import enum
import ssl
import typing
import urllib.error
import urllib.request

import certifi


class Priority(enum.IntEnum):
    LOW = 2
    DEFAULT = 3
    HIGH = 4


@dataclasses.dataclass(frozen=True)
class Message:
    title: str
    body: str
    priority: Priority
    tags: tuple[str, ...] = ()


class SendError(Exception):
    pass


class Notifier(typing.Protocol):
    def send(self, message: Message) -> None: ...


class NtfyNotifier:
    def __init__(self, server: str, topic: str, timeout: float = 15) -> None:
        self._url = f"{server.rstrip('/')}/{topic}"
        self._timeout = timeout
        self._context = ssl.create_default_context(cafile=certifi.where())

    def send(self, message: Message) -> None:
        headers = {
            "Title": message.title,
            "Priority": str(int(message.priority)),
        }
        if message.tags:
            headers["Tags"] = ",".join(message.tags)
        request = urllib.request.Request(
            self._url,
            data=message.body.encode(),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(
                request, timeout=self._timeout, context=self._context
            ) as response:
                response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise SendError(f"ntfy send to {self._url} failed: {error}") from error
