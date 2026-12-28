"""Read a completed AD5933 point from an already configured, stationary device.

Importing this module never opens a bus. The caller owns the device, configuration
and bus lifetime. Only supply a stable completed point, with no concurrent sweep.
"""
from signal_model import decode_registers

ADDRESS = 0x0D
STATUS = 0x8F
DATA_VALID = 0x02


def read_completed_point(bus):
    """Use an existing SMBus-compatible reader. No sweep or control writes."""
    def byte(register):
        value = bus.read_byte_data(ADDRESS, register)
        if type(value) is not int or not 0 <= value <= 255:
            raise ValueError("Invalid register byte")
        return value
    if not byte(STATUS) & DATA_VALID:
        raise RuntimeError("No completed DFT point. Data registers were not read.")
    return decode_registers(bytes(byte(reg) for reg in range(0x94, 0x98)))
