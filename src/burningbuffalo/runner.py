import dataclasses
import time
import typing

import burningbuffalo.disk
import burningbuffalo.monitor

# Wall-clock time is used, and the loop wakes often, so a check that fell due
# while the Mac slept runs within this many seconds of waking.
TICK_SECONDS = 30


@dataclasses.dataclass(frozen=True)
class Schedule:
    path: str
    check_seconds: float
    heartbeat_seconds: float


def run_forever(
    monitor: burningbuffalo.monitor.Monitor,
    schedule: Schedule,
    *,
    clock: typing.Callable[[], float] = time.time,
    sleep: typing.Callable[[float], None] = time.sleep,
) -> typing.NoReturn:
    now = clock()
    next_check = now
    next_heartbeat = now + schedule.heartbeat_seconds
    while True:
        now = clock()
        if now >= next_check:
            monitor.check(burningbuffalo.disk.read(schedule.path))
            next_check = now + schedule.check_seconds
        if now >= next_heartbeat:
            sent = monitor.heartbeat(burningbuffalo.disk.read(schedule.path))
            wait = schedule.heartbeat_seconds if sent else schedule.check_seconds
            next_heartbeat = now + wait
        due = min(next_check, next_heartbeat) - clock()
        sleep(min(TICK_SECONDS, max(0.0, due)))
