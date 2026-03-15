"""Hard limits to prevent crashing the printhead."""

from dataclasses import dataclass


@dataclass
class SafetyLimits:
    x_min: float = 0.0
    x_max: float = 235.0
    y_min: float = 0.0
    y_max: float = 235.0
    z_min: float = 0.0
    z_max: float = 250.0
    max_feedrate: float = 5000.0  # mm/min

    def check_xy(self, x: float, y: float) -> None:
        if not (self.x_min <= x <= self.x_max):
            raise ValueError(f"X={x} out of range [{self.x_min}, {self.x_max}]")
        if not (self.y_min <= y <= self.y_max):
            raise ValueError(f"Y={y} out of range [{self.y_min}, {self.y_max}]")

    def check_z(self, z: float) -> None:
        if not (self.z_min <= z <= self.z_max):
            raise ValueError(f"Z={z} out of range [{self.z_min}, {self.z_max}]")

    def check_feedrate(self, f: float) -> None:
        if f <= 0 or f > self.max_feedrate:
            raise ValueError(f"Feedrate={f} out of range (0, {self.max_feedrate}]")
