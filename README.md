# burningbuffalo

Checks free disk space on a schedule and sends one ntfy message when it crosses a threshold, one when it recovers, and a low-priority heartbeat once a day.

Messages go to the ntfy topic `burningbuffalo` on https://ntfy.sh.

Every setting, with its default, is in /Users/mtm/pdev/taylormonacelli/burningbuffalo/config.toml.

## Install

```sh
mkdir -p /Users/mtm/.config/burningbuffalo
cp /Users/mtm/pdev/taylormonacelli/burningbuffalo/config.toml /Users/mtm/.config/burningbuffalo/config.toml
cp /Users/mtm/pdev/taylormonacelli/burningbuffalo/com.taylormonacelli.burningbuffalo.plist /Users/mtm/Library/LaunchAgents/
```

## Turn on and off

```sh
launchctl bootstrap gui/501 /Users/mtm/Library/LaunchAgents/com.taylormonacelli.burningbuffalo.plist
launchctl bootout gui/501/com.taylormonacelli.burningbuffalo
```

After editing the config or the code, restart it:

```sh
launchctl kickstart -k gui/501/com.taylormonacelli.burningbuffalo
```

A restart forgets the last state when it is kept in memory, so it repeats the alert if the disk is still low.

## Check

```sh
launchctl print gui/501/com.taylormonacelli.burningbuffalo
tail /Users/mtm/Library/Logs/burningbuffalo.stderr.log
```

## Run one check by hand

```sh
uv run --no-active --project /Users/mtm/pdev/taylormonacelli/burningbuffalo burningbuffalo --once --verbose
```

## Preview every message

Sends the low alert, both heartbeats, and the all-clear for a simulated sequence, with titles starting `demo:`, without touching the running agent.

```sh
uv run --no-active --project /Users/mtm/pdev/taylormonacelli/burningbuffalo burningbuffalo --config /Users/mtm/.config/burningbuffalo/config.toml --demo
```

## Test

```sh
uv run --no-active --project /Users/mtm/pdev/taylormonacelli/burningbuffalo pytest /Users/mtm/pdev/taylormonacelli/burningbuffalo/tests
```
