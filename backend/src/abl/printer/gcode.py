"""G-code command builders for Marlin firmware."""


def home_all() -> str:
    return "G28"


def home_xy() -> str:
    return "G28 X Y"


def move_xy(x: float, y: float, feedrate: float = 3000.0) -> str:
    return f"G1 X{x:.2f} Y{y:.2f} F{feedrate:.0f}"


def move_z(z: float, feedrate: float = 1000.0) -> str:
    return f"G1 Z{z:.2f} F{feedrate:.0f}"


def move_xyz(x: float, y: float, z: float, feedrate: float = 3000.0) -> str:
    return f"G1 X{x:.2f} Y{y:.2f} Z{z:.2f} F{feedrate:.0f}"


def wait_for_moves() -> str:
    return "M400"


def get_position() -> str:
    return "M114"


def set_absolute() -> str:
    return "G90"


def set_relative() -> str:
    return "G91"


def disable_steppers() -> str:
    return "M84"


def emergency_stop() -> str:
    return "M112"


def set_fan_speed(speed: int = 0) -> str:
    """0-255."""
    return f"M106 S{speed}"
