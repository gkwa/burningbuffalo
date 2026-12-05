import sys

import burningbuffalo.config
import burningbuffalo.demo
import burningbuffalo.disk
import burningbuffalo.monitor
import burningbuffalo.notifier
import burningbuffalo.runner
import burningbuffalo.state


def run(settings: burningbuffalo.config.Settings, *, once: bool, demo: bool) -> None:
    notifier = burningbuffalo.notifier.NtfyNotifier(
        settings.ntfy_server, settings.ntfy_topic
    )
    if demo:
        lines = burningbuffalo.demo.run(
            notifier,
            settings.path,
            settings.low_below_percent,
            settings.ok_above_percent,
        )
        sys.stdout.write("\n".join(lines) + "\n")
        return
    monitor = burningbuffalo.monitor.Monitor(
        store=burningbuffalo.state.make(settings.state_store, settings.state_file),
        notifier=notifier,
        low_below_percent=settings.low_below_percent,
        ok_above_percent=settings.ok_above_percent,
    )
    if once:
        monitor.check(burningbuffalo.disk.read(settings.path))
        return
    schedule = burningbuffalo.runner.Schedule(
        path=settings.path,
        check_seconds=settings.check_interval_minutes * 60,
        heartbeat_seconds=settings.heartbeat_interval_hours * 3600,
    )
    burningbuffalo.runner.run_forever(monitor, schedule)
