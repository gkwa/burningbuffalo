import time
import typing

import burningbuffalo.disk
import burningbuffalo.monitor

# Wall-clock time is used, and the loop wakes often, so a check that fell due
# while the Mac slept runs within this many seconds of waking.
TICK_SECONDS = 30


def run_forever(
    monitor: burningbuffalo.monitor.Monitor,
    path: str,
    check_seconds: float,
    heartbeat_seconds: float,
    clock: typing.Callable[[], float] = time.time,
    sleep: typing.Callable[[float], None] = time.sleep,
) -> typing.NoReturn:
    now = clock()
    next_check = now
    next_heartbeat = now + heartbeat_seconds
    while True:
        now = clock()
        if now >= next_check:
            monitor.check(burningbuffalo.disk.read(path))
            next_check = now + check_seconds
        if now >= next_heartbeat:
            sent = monitor.heartbeat(burningbuffalo.disk.read(path))
            next_heartbeat = now + (heartbeat_seconds if sent else check_seconds)
        sleep(min(TICK_SECONDS, max(0.0, min(next_check, next_heartbeat) - clock())))
