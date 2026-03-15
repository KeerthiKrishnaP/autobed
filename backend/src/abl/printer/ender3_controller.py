import logging
import re

from abl.printer import gcode
from abl.printer.safety_limits import SafetyLimits
from abl.printer.serial_client import PrinterSerial

logger = logging.getLogger(__name__)


class Ender3Controller:
    """High-level control for the Ender 3 Pro."""

    def __init__(self, ser: PrinterSerial, limits: SafetyLimits | None = None):
        self._ser = ser
        self._limits = limits or SafetyLimits()

    @property
    def is_connected(self) -> bool:
        return self._ser.is_connected

    def connect(self) -> None:
        self._ser.connect()
        self._ser.send(gcode.set_absolute())

    def disconnect(self) -> None:
        self._ser.disconnect()

    def home(self) -> None:
        logger.info("Homing all axes")
        self._ser.send(gcode.home_all())
        self._ser.send(gcode.wait_for_moves())

    def move_xy(self, x: float, y: float, feedrate: float = 3000.0) -> None:
        self._limits.check_xy(x, y)
        self._limits.check_feedrate(feedrate)
        self._ser.send(gcode.move_xy(x, y, feedrate))
        self._ser.send(gcode.wait_for_moves())

    def move_z(self, z: float, feedrate: float = 1000.0) -> None:
        self._limits.check_z(z)
        self._limits.check_feedrate(feedrate)
        self._ser.send(gcode.move_z(z, feedrate))
        self._ser.send(gcode.wait_for_moves())

    def move_xyz(self, x: float, y: float, z: float, feedrate: float = 3000.0) -> None:
        self._limits.check_xy(x, y)
        self._limits.check_z(z)
        self._limits.check_feedrate(feedrate)
        self._ser.send(gcode.move_xyz(x, y, z, feedrate))
        self._ser.send(gcode.wait_for_moves())

    def wait_until_idle(self) -> None:
        self._ser.send(gcode.wait_for_moves())

    def get_position(self) -> tuple[float, float, float]:
        """Returns (x, y, z) from M114."""
        resp = self._ser.send(gcode.get_position())
        return self._parse_position(resp)

    def emergency_stop(self) -> None:
        logger.warning("EMERGENCY STOP")
        self._ser.send(gcode.emergency_stop())

    @staticmethod
    def _parse_position(resp: str) -> tuple[float, float, float]:
        """Parse M114 response like 'X:10.00 Y:20.00 Z:5.00 E:0.00'."""
        match = re.search(
            r"X:([+-]?\d+\.?\d*)\s+Y:([+-]?\d+\.?\d*)\s+Z:([+-]?\d+\.?\d*)", resp
        )
        if not match:
            raise ValueError(f"Could not parse position from: {resp}")
        return float(match.group(1)), float(match.group(2)), float(match.group(3))
