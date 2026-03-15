"""Map bed tilt to servo corrections using the 3-point actuator geometry."""

import numpy as np

from abl.models.calibration import CalibrationProfile, ServoCalibration
from abl.models.leveling_result import ServoCorrection
from abl.models.mesh import BedMesh
from abl.solver.plane_fit import fit_plane


def compute_corrections(
    mesh: BedMesh,
    calibration: CalibrationProfile,
    current_angles: dict[str, float] | None = None,
) -> list[ServoCorrection]:
    """
    Given a measured mesh and servo calibration, compute how much each servo
    must rotate to flatten the bed.

    Strategy:
      1. Fit a plane z = a*x + b*y + c to the mesh.
      2. Evaluate that plane at each servo's (x, y) position.
      3. Convert the Z offset at each servo to a delta angle.
    """
    a, b, c = fit_plane(mesh)

    # Mean Z of the plane (target level)
    zs = [pt.z for pt in mesh.points if pt.z is not None]
    z_mean = float(np.mean(zs))

    corrections: list[ServoCorrection] = []
    for servo in calibration.servos:
        # Z value of the fitted plane at this servo's position
        z_at_servo = a * servo.x + b * servo.y + c
        # How far off from the mean
        z_error = z_at_servo - z_mean
        # Convert mm error to degrees
        angle_delta = -z_error / servo.mm_per_degree  # negative: higher = turn down

        cur = (current_angles or {}).get(servo.name, servo.neutral_angle)
        corrections.append(
            ServoCorrection(
                name=servo.name,
                current_angle=cur,
                target_angle=cur + angle_delta,
            )
        )

    return corrections
