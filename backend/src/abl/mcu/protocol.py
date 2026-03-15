"""
MCU serial protocol definitions.

Commands sent to MCU:
    PING
    STATUS
    READ_SENSOR
    SET_SERVO A 91.2
    SET_ALL 91.2 88.0 95.4
    HOME_SERVOS
    STOP

Responses from MCU:
    OK
    ERR <message>
    DIST <float>
    STATUS <state>
    PONG
"""


class McuCommand:
    PING = "PING"
    STATUS = "STATUS"
    READ_SENSOR = "READ_SENSOR"
    HOME_SERVOS = "HOME_SERVOS"
    STOP = "STOP"

    @staticmethod
    def set_servo(name: str, angle: float) -> str:
        return f"SET_SERVO {name} {angle:.1f}"

    @staticmethod
    def set_all(a: float, b: float, c: float) -> str:
        return f"SET_ALL {a:.1f} {b:.1f} {c:.1f}"


class McuResponse:
    """Parse a raw response line from the MCU."""

    def __init__(self, raw: str):
        self.raw = raw.strip()
        parts = self.raw.split(maxsplit=1)
        self.tag = parts[0] if parts else ""
        self.payload = parts[1] if len(parts) > 1 else ""

    @property
    def is_ok(self) -> bool:
        return self.tag == "OK"

    @property
    def is_error(self) -> bool:
        return self.tag == "ERR"

    @property
    def is_distance(self) -> bool:
        return self.tag == "DIST"

    @property
    def distance(self) -> float:
        if not self.is_distance:
            raise ValueError(f"Not a distance response: {self.raw}")
        return float(self.payload)

    @property
    def status(self) -> str:
        if self.tag != "STATUS":
            raise ValueError(f"Not a status response: {self.raw}")
        return self.payload

    def __repr__(self) -> str:
        return f"McuResponse({self.raw!r})"
