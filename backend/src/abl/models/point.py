from dataclasses import dataclass


@dataclass
class ProbePoint:
    """A single point on the bed with an optional measured distance."""

    x: float
    y: float
    z: float | None = None  # measured distance, None if not yet probed
