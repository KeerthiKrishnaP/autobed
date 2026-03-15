"""Pydantic models for the REST API request/response shapes."""

from pydantic import BaseModel


class StatusResponse(BaseModel):
    printer_connected: bool
    mcu_connected: bool


class ConnectRequest(BaseModel):
    printer_port: str | None = None
    printer_baud: int | None = None
    mcu_port: str | None = None
    mcu_baud: int | None = None


class MeshPointDTO(BaseModel):
    x: float
    y: float
    z: float | None = None


class MeshResponse(BaseModel):
    rows: int
    cols: int
    points: list[MeshPointDTO]
    complete: bool


class ServoCorrectionDTO(BaseModel):
    name: str
    current_angle: float
    target_angle: float
    delta: float


class LevelingResultResponse(BaseModel):
    max_deviation: float
    iterations: int
    converged: bool
    corrections: list[ServoCorrectionDTO]


class ScanProgressDTO(BaseModel):
    current: int
    total: int
    distance: float


class ErrorResponse(BaseModel):
    detail: str
