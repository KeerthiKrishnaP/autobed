"""Top-level orchestrator that ties all subsystems together."""

import logging

from abl.config import Config
from abl.models.leveling_result import LevelingResult
from abl.models.mesh import BedMesh
from abl.mcu.sensor_controller import SensorController
from abl.mcu.serial_client import McuSerial
from abl.mcu.servo_controller import ServoController
from abl.printer.ender3_controller import Ender3Controller
from abl.printer.serial_client import PrinterSerial
from abl.scanning.scanner import Scanner
from abl.solver.iterative_leveling import run_leveling

logger = logging.getLogger(__name__)


class AppController:
    """Single entry point for the UI / API layer."""

    def __init__(self, config: Config | None = None):
        self.config = config or Config()

        # Printer
        self._printer_serial = PrinterSerial(self.config.printer_port, self.config.printer_baud)
        self.printer = Ender3Controller(self._printer_serial)

        # MCU
        self._mcu_serial = McuSerial(self.config.mcu_port, self.config.mcu_baud)
        self.sensor = SensorController(self._mcu_serial)
        self.servos = ServoController(
            self._mcu_serial,
            self.config.servo_min_angle,
            self.config.servo_max_angle,
        )

        # Scanner (created on demand with optional callback)
        self._scanner: Scanner | None = None
        self._last_mesh: BedMesh | None = None
        self._last_result: LevelingResult | None = None

    # ── Connection ───────────────────────────────────────────────

    def connect_printer(self) -> None:
        self.printer.connect()

    def connect_mcu(self) -> None:
        self._mcu_serial.connect()
        # Verify MCU is alive
        from abl.mcu.protocol import McuCommand
        self._mcu_serial.send(McuCommand.PING)

    def disconnect_all(self) -> None:
        self.printer.disconnect()
        self._mcu_serial.disconnect()

    # ── Actions ──────────────────────────────────────────────────

    def home(self) -> None:
        self.printer.home()

    def start_scan(self, on_point=None) -> BedMesh:
        self._scanner = Scanner(self.printer, self.sensor, self.config, on_point=on_point)
        self._last_mesh = self._scanner.scan()
        return self._last_mesh

    def run_leveling_cycle(self, on_point=None) -> LevelingResult:
        scanner = Scanner(self.printer, self.sensor, self.config, on_point=on_point)
        self._last_result = run_leveling(scanner, self.servos, self.config)
        return self._last_result

    def calibrate(self) -> None:
        """Home servos to neutral — starting point for manual calibration."""
        self.servos.home()

    def emergency_stop(self) -> None:
        logger.warning("EMERGENCY STOP triggered")
        self.servos.stop()
        self.printer.emergency_stop()

    def abort_scan(self) -> None:
        if self._scanner:
            self._scanner.abort()

    # ── State ────────────────────────────────────────────────────

    @property
    def last_mesh(self) -> BedMesh | None:
        return self._last_mesh

    @property
    def last_result(self) -> LevelingResult | None:
        return self._last_result

    @property
    def status(self) -> dict:
        return {
            "printer_connected": self.printer.is_connected,
            "mcu_connected": self._mcu_serial.is_connected,
        }
