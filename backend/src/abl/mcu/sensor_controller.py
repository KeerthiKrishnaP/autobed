import logging
import statistics

from abl.mcu.protocol import McuCommand
from abl.mcu.serial_client import McuSerial

logger = logging.getLogger(__name__)


class SensorController:
    """Reads the distance sensor via the MCU."""

    def __init__(self, ser: McuSerial):
        self._ser = ser

    def read_distance(self) -> float:
        """Take a single sensor reading."""
        resp = self._ser.send(McuCommand.READ_SENSOR)
        return resp.distance

    def read_averaged(self, samples: int = 5) -> float:
        """Take multiple readings and return the median (robust to outliers)."""
        readings = [self.read_distance() for _ in range(samples)]
        value = statistics.median(readings)
        logger.debug("Sensor readings: %s → median %.3f", readings, value)
        return value
