import dataclasses

import burningbuffalo.disk
import burningbuffalo.monitor
import burningbuffalo.notifier
import burningbuffalo.state

# Free space for each simulated check, walking through every state change.
STEPS = (
    (1.5, "check: below the low line, sends the low alert"),
    (1.2, "check: worse, but already low, so silent"),
    (2.5, "check: between the lines, still low, so silent"),
    (None, "daily heartbeat while low"),
    (3.5, "check: above the ok line, sends the all-clear"),
    (2.5, "check: between the lines, still ok, so silent"),
    (None, "daily heartbeat while ok"),
)


class PrefixNotifier:
    """Mark every title so demo messages are not mistaken for real alerts."""

    def __init__(self, inner: burningbuffalo.notifier.Notifier, prefix: str) -> None:
        self._inner = inner
        self._prefix = prefix

    def send(self, message: burningbuffalo.notifier.Message) -> None:
        title = f"{self._prefix}{message.title}"
        self._inner.send(dataclasses.replace(message, title=title))


def run(
    notifier: burningbuffalo.notifier.Notifier,
    path: str,
    low_below_percent: float,
    ok_above_percent: float,
) -> list[str]:
    # Returns one line per step, for the terminal.
    monitor = burningbuffalo.monitor.Monitor(
        burningbuffalo.state.MemoryStore(),
        PrefixNotifier(notifier, "demo: "),
        low_below_percent,
        ok_above_percent,
    )
    total = burningbuffalo.disk.read(path).total_bytes
    percent = 0.0
    lines = []
    for step, (value, description) in enumerate(STEPS, start=1):
        if value is not None:
            percent = value
        reading = burningbuffalo.disk.Reading(path, int(total * percent / 100), total)
        if value is None:
            monitor.heartbeat(reading)
        else:
            monitor.check(reading)
        lines.append(f"{step}. {percent:g}% free, {description}")
    return lines
