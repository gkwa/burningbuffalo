import logging
import socket

import burningbuffalo.disk
import burningbuffalo.notifier
import burningbuffalo.state

log = logging.getLogger(__name__)

Message = burningbuffalo.notifier.Message
Priority = burningbuffalo.notifier.Priority
State = burningbuffalo.state.State


class Monitor:
    """Sends one message per state transition, and records the new state
    only after the message was accepted."""

    def __init__(
        self,
        store: burningbuffalo.state.Store,
        notifier: burningbuffalo.notifier.Notifier,
        low_below_percent: float,
        ok_above_percent: float,
    ) -> None:
        self._store = store
        self._notifier = notifier
        self._low_below = low_below_percent
        self._ok_above = ok_above_percent
        self._host = socket.gethostname()

    def check(self, reading: burningbuffalo.disk.Reading) -> None:
        current = self._store.load()
        target = self._next_state(current, reading.free_percent)
        if target == current:
            return
        if not self._deliver(self._transition_message(target, reading)):
            return
        self._store.save(target)
        log.info("state %s -> %s: %s", current, target, reading.describe())

    def heartbeat(self, reading: burningbuffalo.disk.Reading) -> bool:
        state = self._store.load()
        message = Message(
            title=f"burningbuffalo running on {self._host}",
            body=f"state {state}, {reading.describe()}",
            priority=Priority.LOW,
            tags=("heartbeat",),
        )
        return self._deliver(message)

    def _next_state(self, current: State, free_percent: float) -> State:
        if current == State.OK and free_percent < self._low_below:
            return State.LOW
        if current == State.LOW and free_percent > self._ok_above:
            return State.OK
        return current

    def _transition_message(
        self, target: State, reading: burningbuffalo.disk.Reading
    ) -> Message:
        if target == State.LOW:
            return Message(
                title=f"disk low on {self._host}",
                body=(
                    f"{reading.describe()}, below {self._low_below:g}% "
                    f"({reading.size_at(self._low_below)})"
                ),
                priority=Priority.HIGH,
                tags=("warning",),
            )
        return Message(
            title=f"disk ok on {self._host}",
            body=(
                f"{reading.describe()}, above {self._ok_above:g}% "
                f"({reading.size_at(self._ok_above)})"
            ),
            priority=Priority.DEFAULT,
            tags=("white_check_mark",),
        )

    def _deliver(self, message: Message) -> bool:
        try:
            self._notifier.send(message)
        except burningbuffalo.notifier.SendError as error:
            log.warning("%s; will retry on the next check", error)
            return False
        return True
