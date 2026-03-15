from dataclasses import dataclass, field

from abl.models.calibration import CalibrationProfile, ServoCalibration


def _default_calibration() -> CalibrationProfile:
    """Default 3-point servo layout for an Ender 3 Pro 235x235 bed."""
    return CalibrationProfile(
        servos=[
            ServoCalibration(name="A", neutral_angle=90.0, x=30.0, y=30.0),
            ServoCalibration(name="B", neutral_angle=90.0, x=205.0, y=30.0),
            ServoCalibration(name="C", neutral_angle=90.0, x=117.5, y=205.0),
        ],
        sensor_offset_z=0.0,
        probe_height=5.0,
    )


@dataclass
class Config:
    # Serial ports
    printer_port: str = "/dev/ttyUSB0"
    printer_baud: int = 115200
    mcu_port: str = "/dev/ttyUSB1"
    mcu_baud: int = 115200

    # Bed dimensions (Ender 3 Pro)
    bed_x_min: float = 10.0
    bed_x_max: float = 225.0
    bed_y_min: float = 10.0
    bed_y_max: float = 225.0

    # Scanning grid
    grid_rows: int = 5
    grid_cols: int = 5

    # Motion
    travel_feedrate: float = 3000.0  # mm/min
    probe_feedrate: float = 1000.0  # mm/min

    # Leveling tolerances
    tolerance_mm: float = 0.05
    max_iterations: int = 10

    # Servo limits
    servo_min_angle: float = 0.0
    servo_max_angle: float = 180.0

    # Sensor
    sensor_samples: int = 5  # readings to average per point
    sensor_settle_ms: int = 200  # wait after move before reading

    # Calibration
    calibration: CalibrationProfile = field(default_factory=_default_calibration)
