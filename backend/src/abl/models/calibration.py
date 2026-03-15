from dataclasses import dataclass, field


@dataclass
class ServoCalibration:
    """Maps a servo name to its neutral angle and position on the bed."""

    name: str  # "A", "B", "C"
    neutral_angle: float  # angle where the actuator is at zero offset
    x: float  # bed X position of this actuator
    y: float  # bed Y position of this actuator
    mm_per_degree: float = 0.1  # linear travel per degree of servo rotation


@dataclass
class CalibrationProfile:
    """Full calibration state for the system."""

    servos: list[ServoCalibration] = field(default_factory=list)
    sensor_offset_z: float = 0.0  # distance from nozzle tip to sensor
    probe_height: float = 5.0  # Z height at which sensor readings are taken
