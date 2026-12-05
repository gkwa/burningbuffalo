import argparse
import importlib.metadata
import logging
import pathlib
import sys

import burningbuffalo.config
import burningbuffalo.demo
import burningbuffalo.disk
import burningbuffalo.monitor
import burningbuffalo.notifier
import burningbuffalo.runner
import burningbuffalo.state


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Notify once through ntfy when free disk space crosses a threshold"
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {importlib.metadata.version('burningbuffalo')}",
    )
    parser.add_argument(
        "--config",
        type=pathlib.Path,
        default=burningbuffalo.config.DEFAULT_PATH,
        help=f"settings file (default {burningbuffalo.config.DEFAULT_PATH})",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="run a single check and exit instead of looping",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="send every kind of message for a simulated sequence, then exit",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=0,
        help="increase log level, repeatable",
    )
    return parser.parse_args(argv)


def configure_logging(verbosity: int) -> None:
    level = [logging.WARNING, logging.INFO, logging.DEBUG][min(verbosity, 2)]
    logging.basicConfig(
        level=level,
        stream=sys.stderr,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    configure_logging(args.verbose)
    try:
        settings = burningbuffalo.config.load(args.config)
    except (OSError, ValueError) as error:
        sys.exit(f"bad config: {error}")
    notifier = burningbuffalo.notifier.NtfyNotifier(
        settings.ntfy_server, settings.ntfy_topic
    )
    if args.demo:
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
    if args.once:
        monitor.check(burningbuffalo.disk.read(settings.path))
        return
    schedule = burningbuffalo.runner.Schedule(
        path=settings.path,
        check_seconds=settings.check_interval_minutes * 60,
        heartbeat_seconds=settings.heartbeat_interval_hours * 3600,
    )
    burningbuffalo.runner.run_forever(monitor, schedule)
