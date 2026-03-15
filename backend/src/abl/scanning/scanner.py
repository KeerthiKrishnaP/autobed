import logging
import time
from typing import Callable

from abl.config import Config
from abl.models.mesh import BedMesh
from abl.mcu.sensor_controller import SensorController
from abl.printer.ender3_controller import Ender3Controller
from abl.scanning.mesh_generator import generate_grid

logger = logging.getLogger(__name__)


class Scanner:
    """Moves the printhead over the bed and records sensor distances."""

    def __init__(
        self,
        printer: Ender3Controller,
        sensor: SensorController,
        config: Config,
        on_point: Callable[[int, int, float], None] | None = None,
    ):
        self._printer = printer
        self._sensor = sensor
        self._config = config
        self._on_point = on_point  # callback(index, total, distance)
        self._abort = False

    def abort(self) -> None:
        self._abort = True

    def scan(self) -> BedMesh:
        """Run a full bed scan and return the populated mesh."""
        cfg = self._config
        self._abort = False

        mesh = generate_grid(
            cfg.bed_x_min,
            cfg.bed_x_max,
            cfg.bed_y_min,
            cfg.bed_y_max,
            cfg.grid_rows,
            cfg.grid_cols,
        )

        # Raise Z to probe height before starting
        self._printer.move_z(cfg.calibration.probe_height, cfg.probe_feedrate)

        total = len(mesh.points)
        for i, point in enumerate(mesh.points):
            if self._abort:
                logger.warning("Scan aborted at point %d/%d", i, total)
                break

            # Move to probe position
            self._printer.move_xy(point.x, point.y, cfg.travel_feedrate)

            # Settle time for vibrations to damp out
            time.sleep(cfg.sensor_settle_ms / 1000.0)

            # Read sensor
            distance = self._sensor.read_averaged(cfg.sensor_samples)
            point.z = distance

            logger.info(
                "Point %d/%d  (%.1f, %.1f) → %.3f mm",
                i + 1, total, point.x, point.y, distance,
            )

            if self._on_point:
                self._on_point(i + 1, total, distance)

        return mesh
