# LiftLog

An open-source data aggregator for Wiener Linien data on escalator and elevator downtime.

## What it does

A simple script (`main.py`) calls the following API at a fixed interval (5 minutes) and saves each response as a JSON file in `data/`, named by its UTC timestamp:

`https://www.wienerlinien.at/ogd_realtime/trafficInfoList?name=aufzugsinfo`

| Option | Effect |
|---|---|
| `--interval` | Seconds between API calls (default: 300) |
| `--debug` | For development only: does not keep a history of responses |

## What it should eventually do

- Collect all API data in a single database, polling continuously over a long period.
    - The database must use PostgreSQL in a Docker environment.
- Provide access to this database through a public API and/or a web app.
- Offer features, analytics and statistics based on this data.

## Setup

On Termux:

```bash
pkg install python git
git clone <repo-url>
cd <repo-folder>
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

You should see a startup message, then a new JSON file in `data/` within a few seconds. Stop it with Ctrl+C.

## The server

As of commit `c8cc3cd4e44e524a1c260b4fd02fc56dfd0065b7`, the script runs on the server (Termux on Android) as a runit service called `liftlog`, managed by `termux-services`.


### Service files

These live in `$PREFIX/var/service/liftlog/`, outside this repository:

- `run`: changes to the project folder, then starts `main.py` with the Python from `.venv`.
- `finish`: runs whenever `run` exits. Waits 10 seconds to slow down crash loops.
- `log/run`: symlink to the `svlogger` script from `termux-services`.

### Recreating the service

Complete the setup above, run `pkg install termux-services`, then log out and back in. From the project folder:

```bash
APP=$(pwd)
S=$HOME/.sv-build/liftlog
mkdir -p "$S/log"

cat > "$S/run" <<EOF
#!$PREFIX/bin/sh
cd "$APP" || exit 1
exec "$APP/.venv/bin/python" -u main.py 2>&1
EOF

cat > "$S/finish" <<EOF
#!$PREFIX/bin/sh
sleep 10
EOF

chmod +x "$S/run" "$S/finish"
ln -s "$PREFIX/share/termux-services/svlogger" "$S/log/run"
mv "$S" "$PREFIX/var/service/"
ln -s "$PREFIX/var/log/sv/liftlog/current" app.log
```

The folder is built elsewhere and then moved, so runit never sees a half-finished service. It starts within about 5 seconds. Check with `sv status liftlog`, which should begin with `run:`.

### Logging

`main.py` logs to stdout. runit pipes this to `svlogger`, which writes it to `$PREFIX/var/log/sv/liftlog/current`. For convenience, `app.log` in the project folder is a symlink to that file.

### Operations

| Task | Command |
|---|---|
| Check status | `sv status liftlog` |
| Follow logs | `tail -f app.log` |
| Stop until next reboot | `sv down liftlog` |
| Start again | `sv up liftlog` |
| Turn off permanently | `sv-disable liftlog` |

To deploy a change, run this in the project folder:

```bash
git pull
sv restart liftlog
```

