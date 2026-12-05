# unipi-client

A flask app to run on the UniPi Pi for controlling the relays.

## Design

The split Flask app is in the panel — five files under a relay_api/ package, each headed by a # FILE: comment showing where its content goes. Design highlights:

**Architecture**: Application-factory pattern (create_app()), a Blueprint for the routes, a Config class, and — the key addition — a RelayBoard wrapper that adds a thread lock around the UniPiRelay library. That lock matters: Flask can serve concurrent requests, and your library does a read-modify-write of the MCP23008 latch for every operation. Without the lock, two simultaneous requests could interleave their reads/writes and clobber each other's state.

## Endpoints:

Method & path	Effect
- GET /api/relays	JSON list of all 8 relay states
- GET /api/relays/3	state of relay 3
- POST /api/relays/3/on	relay 3 on
- POST /api/relays/3/off	relay 3 off
- POST /api/relays/3/toggle	flip relay 3, returns new state
- POST /api/relays/3 with {"state": true}	set via body
- POST /api/relays/all/on / all/off	bulk control
- GET /healthz	liveness probe that doesn't touch I2C

## Setup

```bash
sudo apt install python3-smbus2 python3-flask
python3 relay_api/wsgi.py
```

