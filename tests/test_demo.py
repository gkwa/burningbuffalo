import burningbuffalo.demo
import burningbuffalo.notifier


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[burningbuffalo.notifier.Message] = []

    def send(self, message: burningbuffalo.notifier.Message) -> None:
        self.sent.append(message)


def test_demo_sends_each_kind_once_with_prefix() -> None:
    notifier = FakeNotifier()
    lines = burningbuffalo.demo.run(notifier, "/", 2.0, 3.0)
    assert len(lines) == len(burningbuffalo.demo.STEPS)
    assert [int(message.priority) for message in notifier.sent] == [4, 2, 3, 2]
    assert all(message.title.startswith("demo: ") for message in notifier.sent)
