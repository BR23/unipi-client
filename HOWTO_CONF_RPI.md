# HOW TO SETUP THE RASPBERRY PY

## Step 1 — Enable I2C and the RTC

On current Raspberry Pi OS (Bookworm, which matches your 6.12 kernel), edit /boot/firmware/config.txt and add:

```conf
include config_unipi.inc
```

Create this included file /boot/firmware/config_unipi.inc with the following content:

```conf
dtparam=i2c_arm=on
dtparam=i2c_baudrate=400000
dtoverlay=i2c-rtc,mcp7941x
```

Then add to /etc/modules (TODO: should work /etc/modules-load.d/ and not directly in this file):

```conf
i2c-dev
ds2482
```

Reboot, and verify with `ls /dev/i2c*` — you should see i2c-1 and the rtc0 device from the overlay.

## Step 2 — Verify the chips respond

Install `i2c-tools` (`sudo apt install i2c-tools`) and run:

```bash
i2cdetect -y 1
```

You should see devices at 18, 20, 68, and 6f (plus possibly 50-ish for the EEPROM). If the bus is empty, check the board is seated on the 26-pin header and that power is connected (JP1 jumper fitted powers the Pi from the UniPi's 12V input).

## (OPTIONAL) Step 3 — Instantiate the 1-Wire bridge

Unless the kernel does it automatically, create the DS2482 device:

echo ds2482 0x18 | sudo tee /sys/bus/i2c/devices/i2c-1/new_device

Add that line to /etc/rc.local before exit 0 to persist across reboots. After that, 1-Wire sensors plugged into the RJ45 port appear under /sys/bus/w1/devices/.

## Step 4 — Talk to the hardware

Two routes:

Quick CLI test — toggle all relays on/off through the MCP23008 (register 0x09 is the output latch):

i2cset -y 1 0x20 0x00 0x00   # set all pins as outputs (IODIR)
i2cset -y 1 0x20 0x09 0xFF   # all relays ON
i2cset -y 1 0x20 0x09 0x00   # all relays OFF

(The MCP23008 bit↔relay mapping is documented in the UniPi manual's "MCP23008 pin map" table)
