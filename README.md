# unipi-client

A Unipi / EVOK client for use in the birdroom.

## Usage

The `circuit` can be from 1 to 8.

```python
import unipilib

# Print status of relay 1
inipilib.status(circuit=1)

# Turn on relay 1
inipilib.on(circuit=1)

# Turn off relay 1
inipilib.off(circuit=1)
```
