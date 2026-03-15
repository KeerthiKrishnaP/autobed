"""Iterative scan-correct-rescan loop until the bed is flat enough."""

import logging

from abl.config import Config
from abl.models.leveling_result import LevelingResult
from abl.mcu.servo_controller import ServoController
from abl.scanning.scanner import Scanner
from abl.solver.actuator_mapper import compute_corrections
from abl.solver.plane_fit import mesh_range

logger = logging.getLogger(__name__)


def run_leveling(
    scanner: Scanner,
    servos: ServoController,
    config: Config,
) -> LevelingResult:
    """
    Iterative leveling loop:
      1. Scan the bed
      2. Compute servo corrections
      3. Apply corrections
      4. Re-scan to verify
      5. Repeat until within tolerance or max iterations reached
    """
    cal = config.calibration
    tolerance = config.tolerance_mm
    max_iter = config.max_iterations

    # Track current servo angles (start from neutral)
    angles = {s.name: s.neutral_angle for s in cal.servos}

    mesh_before = scanner.scan()
    result = LevelingResult(mesh_before=mesh_before)

    for iteration in range(1, max_iter + 1):
        deviation = mesh_range(result.mesh_before if result.mesh_after is None else result.mesh_after)
        logger.info("Iteration %d: deviation = %.3f mm (tolerance = %.3f)", iteration, deviation, tolerance)

        if deviation <= tolerance:
            result.converged = True
            result.max_deviation = deviation
            result.iterations = iteration
            logger.info("Converged after %d iteration(s)", iteration)
            return result

        # Compute and apply corrections
        current_mesh = result.mesh_after if result.mesh_after else result.mesh_before
        corrections = compute_corrections(current_mesh, cal, angles)
        result.corrections = corrections

        for corr in corrections:
            angles[corr.name] = corr.target_angle

        servos.set_all(angles["A"], angles["B"], angles["C"])
        logger.info(
            "Applied: A=%.1f° B=%.1f° C=%.1f°",
            angles["A"], angles["B"], angles["C"],
        )

        # Re-scan to verify
        result.mesh_after = scanner.scan()
        result.iterations = iteration
        result.max_deviation = mesh_range(result.mesh_after)

    logger.warning("Did not converge after %d iterations (deviation=%.3f mm)", max_iter, result.max_deviation)
    return result
