from dataclasses import dataclass, field

from abl.models.mesh import BedMesh


@dataclass
class ServoCorrection:
    """How much a single servo needs to move."""

    name: str
    current_angle: float
    target_angle: float

    @property
    def delta(self) -> float:
        return self.target_angle - self.current_angle


@dataclass
class LevelingResult:
    """Output of one leveling iteration."""

    mesh_before: BedMesh
    mesh_after: BedMesh | None = None
    corrections: list[ServoCorrection] = field(default_factory=list)
    max_deviation: float = 0.0
    iterations: int = 0
    converged: bool = False
