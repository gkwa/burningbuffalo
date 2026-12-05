import burningbuffalo.disk
import burningbuffalo.monitor
import burningbuffalo.notifier
import burningbuffalo.state

TOTAL = 100 * 1024**3


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[burningbuffalo.notifier.Message] = []
        self.fail = False

    def send(self, message: burningbuffalo.notifier.Message) -> None:
        if self.fail:
            msg = "offline"
            raise burningbuffalo.notifier.SendError(msg)
        self.sent.append(message)


def reading(percent: float) -> burningbuffalo.disk.Reading:
    return burningbuffalo.disk.Reading("/", int(TOTAL * percent / 100), TOTAL)


def make() -> tuple[burningbuffalo.monitor.Monitor, FakeNotifier]:
    notifier = FakeNotifier()
    monitor = burningbuffalo.monitor.Monitor(
        burningbuffalo.state.MemoryStore(), notifier, 2.0, 3.0
    )
    return monitor, notifier


def priorities(notifier: FakeNotifier) -> list[int]:
    return [int(message.priority) for message in notifier.sent]


def test_start_low_alerts_once() -> None:
    monitor, notifier = make()
    for percent in (1.4, 1.4, 0.8, 1.9):
        monitor.check(reading(percent))
    assert priorities(notifier) == [4]


def test_gray_zone_stays_low_then_recovers() -> None:
    monitor, notifier = make()
    for percent in (1.4, 2.5, 3.0, 3.5, 2.5):
        monitor.check(reading(percent))
    assert priorities(notifier) == [4, 3]


def test_messages_show_threshold_size() -> None:
    monitor, notifier = make()
    monitor.check(reading(1.4))
    monitor.check(reading(3.5))
    assert notifier.sent[0].body.endswith("below 2% (2.0G)")
    assert notifier.sent[1].body.endswith("above 3% (3.0G)")


def test_start_ok_is_silent() -> None:
    monitor, notifier = make()
    monitor.check(reading(2.4))
    assert notifier.sent == []


def test_failed_send_retries_next_check() -> None:
    monitor, notifier = make()
    notifier.fail = True
    monitor.check(reading(1.4))
    notifier.fail = False
    monitor.check(reading(1.4))
    monitor.check(reading(1.4))
    assert priorities(notifier) == [4]


def test_heartbeat_is_low_priority() -> None:
    monitor, notifier = make()
    assert monitor.heartbeat(reading(1.4))
    assert priorities(notifier) == [2]
