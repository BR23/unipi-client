# ----------------------------------------------------------------------------
# FILE: relay_api/relay_board.py
# ----------------------------------------------------------------------------
"""
Thread-safe singleton wrapper around the UniPiRelay library.

Flask may serve concurrent requests, and every library call does a
read-modify-write on the MCP23008 output latch over I2C. Serialising
them behind a lock prevents two simultaneous requests from clobbering
each other's latch writes.
"""
import threading

from .unipi_relay import UniPiRelay, UniPiRelayError

from .config import Config


class RelayBoard:
    def __init__(self, app=None):
        self._lock = threading.Lock()
        self._relays = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self._relays = UniPiRelay(
            bus_number=Config.I2C_BUS,
            address=Config.I2C_ADDRESS,
        )
        app.extensions["relay_board"] = self

    # -- helpers ----------------------------------------------------------

    def _validate(self, relay_id):
        if not 1 <= relay_id <= Config.RELAY_COUNT:
            raise UniPiRelayError(f"Relay number must be 1..{Config.RELAY_COUNT}")

    # -- public, thread-safe API -------------------------------------------

    def get_state(self, relay_id):
        self._validate(relay_id)
        with self._lock:
            return self._relays.get(relay_id)

    def set_state(self, relay_id, state):
        self._validate(relay_id)
        with self._lock:
            self._relays.set(relay_id, bool(state))

    def toggle(self, relay_id):
        self._validate(relay_id)
        with self._lock:
            self._relays.toggle(relay_id)
            return self._relays.get(relay_id)

    def get_all_states(self):
        with self._lock:
            # Read pins individually under one lock; 8 cheap I2C reads.
            return {i: self._relays.get(i) for i in range(1, Config.RELAY_COUNT + 1)}

    def set_all(self, state):
        with self._lock:
            if state:
                self._relays.all_on()
            else:
                self._relays.all_off()
