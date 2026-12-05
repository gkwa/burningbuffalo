import argparse
import importlib.metadata
import logging
import pathlib
import sys

import burningbuffalo.app
import burningbuffalo.config
import burningbuffalo.service


def build_parser() -> argparse.ArgumentParser:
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
    commands = parser.add_subparsers(dest="command")
    service = commands.add_parser(
        "service", help="manage the background service (launchd or systemd)"
    )
    service.add_argument("action", choices=burningbuffalo.service.ACTIONS)
    service.add_argument(
        "--backend",
        choices=sorted(burningbuffalo.service.BACKENDS),
        help="service manager to use (default: launchd on macOS, systemd on Linux)",
    )
    service.add_argument(
        "--dry-run",
        action="store_true",
        help="print the commands and files instead of running or writing them",
    )
    return parser


def configure_logging(verbosity: int) -> None:
    level = [logging.WARNING, logging.INFO, logging.DEBUG][min(verbosity, 2)]
    logging.basicConfig(
        level=level,
        stream=sys.stderr,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def manage_service(args: argparse.Namespace) -> None:
    try:
        backend = burningbuffalo.service.make(args.backend, args.config)
        burningbuffalo.service.perform(backend, args.action, dry_run=args.dry_run)
    except (OSError, RuntimeError) as error:
        sys.exit(f"service {args.action} failed: {error}")


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    configure_logging(args.verbose)
    if args.command == "service":
        manage_service(args)
        return
    try:
        settings = burningbuffalo.config.load(args.config)
    except (OSError, ValueError) as error:
        sys.exit(f"bad config: {error}")
    burningbuffalo.app.run(settings, once=args.once, demo=args.demo)
