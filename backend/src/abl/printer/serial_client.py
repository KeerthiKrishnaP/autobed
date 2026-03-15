import logging
import threading
import time

import serial

logger = logging.getLogger(__name__)


class PrinterSerial:
    """Low-level serial transport for the Ender 3 Pro."""

    def __init__(self, port: str, baud: int = 115200, timeout: float = 5.0):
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
        logger.info("Connecting to printer on %s @ %d", self.port, self.baud)
        self._conn = serial.Serial(self.port, self.baud, timeout=self.timeout)
        # Marlin sends startup text after reset — drain it
        time.sleep(2.0)
        self._drain()
        logger.info("Printer connected")

    def disconnect(self) -> None:
        if self._conn and self._conn.is_open:
            self._conn.close()
            logger.info("Printer disconnected")
        self._conn = None

    def send(self, line: str) -> str:
        """Send a single G-code line and wait for 'ok' response."""
        if not self.is_connected or self._conn is None:
            raise ConnectionError("Printer not connected")

        with self._lock:
            cmd = line.strip()
            logger.debug("TX: %s", cmd)
            self._conn.write((cmd + "\n").encode())
            return self._read_response()

    def _read_response(self) -> str:
        """Read lines until we get 'ok' or an error."""
        assert self._conn is not None
        lines: list[str] = []
        while True:
            raw = self._conn.readline().decode(errors="replace").strip()
            if not raw:
                continue
            logger.debug("RX: %s", raw)
            lines.append(raw)
            if raw.startswith("ok"):
                break
            if raw.startswith("Error") or raw.startswith("!!"):
                raise RuntimeError(f"Printer error: {raw}")
        return "\n".join(lines)

    def _drain(self) -> None:
        """Read and discard anything in the serial buffer."""
        assert self._conn is not None
        self._conn.reset_input_buffer()
