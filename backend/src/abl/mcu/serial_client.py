import logging
import threading

import serial

from abl.mcu.protocol import McuResponse

logger = logging.getLogger(__name__)


class McuSerial:
    """Low-level serial transport for the external MCU."""

    def __init__(self, port: str, baud: int = 115200, timeout: float = 3.0):
        self.port = port
        self.baud = baud
        self.timeout = timeout
        self._conn: serial.Serial | None = None
        self._lock = threading.Lock()

    @property
    def is_connected(self) -> bool:
        return self._conn is not None and self._conn.is_open

    def connect(self) -> None:
        if self.is_connected:
            return
        logger.info("Connecting to MCU on %s @ %d", self.port, self.baud)
        self._conn = serial.Serial(self.port, self.baud, timeout=self.timeout)
        # Wait for MCU to reset after serial open
        import time

        time.sleep(1.0)
        self._conn.reset_input_buffer()
        logger.info("MCU connected")

    def disconnect(self) -> None:
        if self._conn and self._conn.is_open:
            self._conn.close()
            logger.info("MCU disconnected")
        self._conn = None

    def send(self, command: str) -> McuResponse:
        """Send a command and return the parsed response."""
        if not self.is_connected or self._conn is None:
            raise ConnectionError("MCU not connected")

        with self._lock:
            cmd = command.strip()
            logger.debug("MCU TX: %s", cmd)
            self._conn.write((cmd + "\n").encode())
            raw = self._conn.readline().decode(errors="replace").strip()
            logger.debug("MCU RX: %s", raw)

            if not raw:
                raise TimeoutError(f"No response from MCU for: {cmd}")

            resp = McuResponse(raw)
            if resp.is_error:
                raise RuntimeError(f"MCU error: {resp.payload}")
            return resp
