# ----------------------------------------------------------------------------
# FILE: relay_api/config.py
# ----------------------------------------------------------------------------
"""Application configuration, overridable via environment variables."""
import os


class Config:
    # UniPi / MCP23008 settings
    I2C_BUS = int(os.environ.get("UNIPI_I2C_BUS", 1))
    I2C_ADDRESS = int(os.environ.get("UNIPI_I2C_ADDRESS", "0x20"), 0)
    RELAY_COUNT = 8

    # Flask settings
    JSON_SORT_KEYS = False
    PROPAGATE_EXCEPTIONS = True
