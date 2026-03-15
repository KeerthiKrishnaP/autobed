import logging

from abl.mcu.protocol import McuCommand
from abl.mcu.serial_client import McuSerial

logger = logging.getLogger(__name__)


class ServoController:
    """Controls the 3 bed-leveling servos via the MCU."""

    NAMES = ("A", "B", "C")

    def __init__(
        self,
        ser: McuSerial,
        min_angle: float = 0.0,
        max_angle: float = 180.0,
    ):
        self._ser = ser
        self.min_angle = min_angle
        self.max_angle = max_angle

    def set_servo(self, name: str, angle: float) -> None:
        name = name.upper()
        if name not in self.NAMES:
            raise ValueError(f"Unknown servo: {name}, expected one of {self.NAMES}")
        angle = self._clamp(angle)
        logger.info("Setting servo %s to %.1f°", name, angle)
        self._ser.send(McuCommand.set_servo(name, angle))

    def set_all(self, a: float, b: float, c: float) -> None:
        a, b, c = self._clamp(a), self._clamp(b), self._clamp(c)
        logger.info("Setting all servos: A=%.1f° B=%.1f° C=%.1f°", a, b, c)
        self._ser.send(McuCommand.set_all(a, b, c))

    def home(self) -> None:
        logger.info("Homing servos to neutral")
        self._ser.send(McuCommand.HOME_SERVOS)

    def stop(self) -> None:
        self._ser.send(McuCommand.STOP)

    def _clamp(self, angle: float) -> float:
        clamped = max(self.min_angle, min(self.max_angle, angle))
        if clamped != angle:
            logger.warning("Clamped servo angle %.1f → %.1f", angle, clamped)
        return clamped
