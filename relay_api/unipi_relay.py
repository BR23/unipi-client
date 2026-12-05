#!/usr/bin/env python3
"""
unipi_relay.py -- Minimal library for controlling the 8 relays on a UniPi 1.0
add-on board for the Raspberry Pi.

The relays are driven by a Microchip MCP23008 8-bit I2C GPIO expander at
address 0x20 on the Pi's I2C bus 1.

Usage as a library:

    from unipi_relay import UniPiRelay

    relays = UniPiRelay()          # bus 1, address 0x20 by default
    relays.on(1)                   # energise relay 1
    relays.off(3)                  # de-energise relay 3
    relays.set(2, True)            # state as bool
    relays.toggle(4)
    relays.all_on()
    relays.all_off()
    state = relays.get(1)          # -> True/False
    mask  = relays.get_mask()      # -> bit per relay, e.g. 0b00000101

Or from the command line:

    python3 unipi_relay.py on 2
    python3 unipi_relay.py off 2
    python3 unipi_relay.py toggle 5
    python3 unipi_relay.py status

Requires: python3, the 'smbus2' package (pip3 install smbus2) or the
classic 'smbus' module shipped with raspbian. I2C must be enabled.
"""

import sys

try:
    from smbus2 import SMBus          # preferred
except ImportError:
    from smbus import SMBus           # legacy raspbian fallback


class UniPiRelayError(Exception):
    """Raised for invalid relay numbers or I2C failures."""


class UniPiRelay:
    """
    Controls the 8 relays of a UniPi 1.0 board via its MCP23008 expander.

    MCP23008 register map (only the ones we need):
        0x00 IODIR   pin direction (1=input, 0=output)   -> all outputs
        0x09 GPIO    read pin levels
        0x0A OLAT    output latch -- what we write to set pins

    Per the UniPi 1.x manual ("MCP23008 pin map"), the relays are wired to
    the expander pins in reverse order:

        Relay 1 -> GP7, Relay 2 -> GP6, ... Relay 8 -> GP0

    Set relay_map_reversed=False if your board turns out to be wired
    straight through (relay N -> GP N-1).
    """

    IODIR = 0x00
    GPIO_REG = 0x09
    OLAT = 0x0A

    def __init__(self,
                 bus_number: int = 1,
                 address: int = 0x20,
                 relay_map_reversed: bool = True,
                 initialise: bool = True):
        """
        bus_number:  I2C bus index -> /dev/i2c<bus_number>. The UniPi sits
                     on bus 1 (i2c_arm) on a Raspberry Pi model B rev 2.
        address:     MCP23008 I2C address, 0x20 on the UniPi.
        relay_map_reversed: relay 1 = GP7 (True, per UniPi manual) or
                     relay 1 = GP0 (False).
        initialise:  configure all MCP23008 pins as outputs at open time.
        """
        self.address = address
        self.relay_map_reversed = relay_map_reversed
        self._bus = SMBus(bus_number)
        if initialise:
            self._initialise()

    # ------------------------------------------------------------------ #
    # low-level helpers
    # ------------------------------------------------------------------ #

    def _initialise(self):
        """Set all 8 expander pins as outputs, keeping current latch state."""
        try:
            # Keep whatever is currently latched so opening the library
            # doesn't clack every relay; just switch direction to output.
            latched = self._bus.read_byte_data(self.address, self.OLAT)
            self._bus.write_byte_data(self.address, self.IODIR, 0x00)  # outputs
            self._bus.write_byte_data(self.address, self.OLAT, latched)
        except OSError as exc:
            raise UniPiRelayError(
                f"Cannot talk to MCP23008 at 0x{self.address:02X}: {exc}. "
                "Is I2C enabled and the UniPi seated?"
            ) from exc

    def _validate(self, relay: int):
        if not 1 <= relay <= 8:
            raise UniPiRelayError(f"Relay number must be 1..8, got {relay}")

    def _relay_bit(self, relay: int) -> int:
        """Return the bit mask for a 1-based relay number."""
        self._validate(relay)
        pin = (8 - relay) if self.relay_map_reversed else (relay - 1)
        return 1 << pin

    def _read_latch(self) -> int:
        return self._bus.read_byte_data(self.address, self.OLAT)

    def _write_latch(self, value: int):
        self._bus.write_byte_data(self.address, self.OLAT, value & 0xFF)

    # ------------------------------------------------------------------ #
    # public API
    # ------------------------------------------------------------------ #

    def on(self, relay: int):
        """Energise a single relay (contacts switch: C-NO closes)."""
        bit = self._relay_bit(relay)
        self._write_latch(self._read_latch() | bit)

    def off(self, relay: int):
        """De-energise a single relay (contacts switch: C-NC closes)."""
        bit = self._relay_bit(relay)
        self._write_latch(self._read_latch() & ~bit & 0xFF)

    def set(self, relay: int, state: bool):
        """Set a relay to a boolean state: True = on, False = off."""
        self.on(relay) if state else self.off(relay)

    def toggle(self, relay: int):
        """Flip a relay to the opposite of its current state."""
        bit = self._relay_bit(relay)
        self._write_latch(self._read_latch() ^ bit)

    def get(self, relay: int) -> bool:
        """Return True if the relay is currently energised."""
        return bool(self._read_latch() & self._relay_bit(relay))

    def get_mask(self) -> int:
        """
        Return the raw output-latch byte. Bit set = relay energised.
        Bit numbering follows expander pins; with the reversed map,
        bit 7 is relay 1 and bit 0 is relay 8.
        """
        return self._read_latch()

    def set_mask(self, mask: int):
        """Energise every relay whose mask bit is 1 in one I2C write."""
        self._write_latch(mask)

    def all_on(self):
        self._write_latch(0xFF)

    def all_off(self):
        self._write_latch(0x00)

    # context-manager support:  with UniPiRelay() as r: ...
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def close(self):
        if getattr(self, "_bus", None) is not None:
            self._bus.close()
            self._bus = None


# ---------------------------------------------------------------------- #
# simple command-line interface
# ---------------------------------------------------------------------- #

def _main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1].lower()
    with UniPiRelay() as r:
        if cmd == "status":
            for relay in range(1, 9):
                print(f"relay {relay}: {'ON' if r.get(relay) else 'off'}")
        elif cmd in ("on", "off") and len(argv) >= 3:
            r.set(int(argv[2]), cmd == "on")
        elif cmd == "toggle" and len(argv) >= 3:
            r.toggle(int(argv[2]))
        elif cmd == "allon":
            r.all_on()
        elif cmd == "alloff":
            r.all_off()
        else:
            print("usage: unipi_relay.py {status|on N|off N|toggle N|allon|alloff}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv))

