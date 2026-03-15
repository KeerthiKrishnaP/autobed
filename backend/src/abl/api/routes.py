from fastapi import APIRouter, HTTPException

from abl.app_controller import AppController
from abl.ui_bridge.dto import (
    ConnectRequest,
    LevelingResultResponse,
    MeshPointDTO,
    MeshResponse,
    ServoCorrectionDTO,
    StatusResponse,
)

router = APIRouter(prefix="/api")

# Shared app controller instance — set by app.py on startup
_ctrl: AppController | None = None


def set_controller(ctrl: AppController) -> None:
    global _ctrl
    _ctrl = ctrl


def get_ctrl() -> AppController:
    if _ctrl is None:
        raise HTTPException(500, "App controller not initialized")
    return _ctrl


# ── Status ───────────────────────────────────────────────────────


@router.get("/status", response_model=StatusResponse)
def status():
    ctrl = get_ctrl()
    s = ctrl.status
    return StatusResponse(**s)


# ── Connection ───────────────────────────────────────────────────


@router.post("/connect/printer")
def connect_printer(req: ConnectRequest | None = None):
    ctrl = get_ctrl()
    if req and req.printer_port:
        ctrl.config.printer_port = req.printer_port
    if req and req.printer_baud:
        ctrl.config.printer_baud = req.printer_baud
    try:
        ctrl.connect_printer()
    except Exception as e:
        raise HTTPException(500, str(e))
    return {"ok": True}


@router.post("/connect/mcu")
def connect_mcu(req: ConnectRequest | None = None):
    ctrl = get_ctrl()
    if req and req.mcu_port:
        ctrl.config.mcu_port = req.mcu_port
    if req and req.mcu_baud:
        ctrl.config.mcu_baud = req.mcu_baud
    try:
        ctrl.connect_mcu()
    except Exception as e:
        raise HTTPException(500, str(e))
    return {"ok": True}


@router.post("/disconnect")
def disconnect():
    ctrl = get_ctrl()
    ctrl.disconnect_all()
    return {"ok": True}


# ── Actions ──────────────────────────────────────────────────────


@router.post("/home")
def home():
    ctrl = get_ctrl()
    try:
        ctrl.home()
    except Exception as e:
        raise HTTPException(500, str(e))
    return {"ok": True}


@router.post("/scan")
def start_scan():
    ctrl = get_ctrl()
    try:
        mesh = ctrl.start_scan()
    except Exception as e:
        raise HTTPException(500, str(e))
    return _mesh_to_response(mesh)


@router.post("/level")
def run_leveling():
    ctrl = get_ctrl()
    try:
        result = ctrl.run_leveling_cycle()
    except Exception as e:
        raise HTTPException(500, str(e))
    return LevelingResultResponse(
        max_deviation=result.max_deviation,
        iterations=result.iterations,
        converged=result.converged,
        corrections=[
            ServoCorrectionDTO(
                name=c.name,
                current_angle=c.current_angle,
                target_angle=c.target_angle,
                delta=c.delta,
            )
            for c in result.corrections
        ],
    )


@router.post("/calibrate")
def calibrate():
    ctrl = get_ctrl()
    try:
        ctrl.calibrate()
    except Exception as e:
        raise HTTPException(500, str(e))
    return {"ok": True}


@router.post("/stop")
def emergency_stop():
    ctrl = get_ctrl()
    ctrl.emergency_stop()
    return {"ok": True}


@router.post("/scan/abort")
def abort_scan():
    ctrl = get_ctrl()
    ctrl.abort_scan()
    return {"ok": True}


# ── Data ─────────────────────────────────────────────────────────


@router.get("/mesh", response_model=MeshResponse)
def get_mesh():
    ctrl = get_ctrl()
    mesh = ctrl.last_mesh
    if mesh is None:
        raise HTTPException(404, "No mesh data — run a scan first")
    return _mesh_to_response(mesh)


def _mesh_to_response(mesh) -> MeshResponse:
    return MeshResponse(
        rows=mesh.rows,
        cols=mesh.cols,
        points=[MeshPointDTO(x=p.x, y=p.y, z=p.z) for p in mesh.points],
        complete=mesh.is_complete(),
    )
