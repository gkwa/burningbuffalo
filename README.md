# burningbuffalo

Checks free disk space on a schedule and sends one ntfy message when it crosses a threshold, one when it recovers, and a low-priority heartbeat once a day.

It runs as a launchd agent on macOS or a systemd user service on Linux, and can run in the foreground under any other supervisor.

## Install

```sh
uv tool install git+https://github.com/gkwa/burningbuffalo
```

## Configure

Settings are read from `$HOME/.config/burningbuffalo/config.toml`, or the file given with `--config`.

Every key and its default is in [config.toml](config.toml).

Change `ntfy_topic` to a name of your own, because anyone who knows a topic name on ntfy.sh can read it.

## Preview every message

```sh
burningbuffalo --demo
```

This sends the low alert, both heartbeats, and the all-clear for a simulated sequence, with titles starting `demo:`, and does not touch the running service.

## Run as a service

```sh
burningbuffalo service install
burningbuffalo service start
burningbuffalo service status
burningbuffalo service restart
burningbuffalo service stop
burningbuffalo service uninstall
```

The backend is launchd on macOS and systemd on Linux, and `--backend launchd` or `--backend systemd` overrides the choice.

Add `--dry-run` to any of these to print the exact commands and files for this machine without running or writing anything.

Restart after editing the config or upgrading.

A restart forgets the last state when it is kept in memory, so it repeats the alert if the disk is still low.

## Logs

On macOS, errors go to `$HOME/Library/Logs/burningbuffalo.stderr.log`.

On Linux, read them with `journalctl --user --unit burningbuffalo`.

On the happy path nothing is logged.

## Develop

```sh
uv tool install --editable .
uv run pytest
uv tool run ruff check
```
