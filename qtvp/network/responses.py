# Module to define response formats for the network module
from pydantic import BaseModel
from requests import Response as Resp
from typing import Any

class BackendInit(BaseModel):
    """Model for backend initialization request."""
    n_bits: int
    sender: str
    receiver: str

class WriteData(BaseModel):
    """Model for write data request."""
    value: int
    bit_pos: int

class ApplyCorrection(BaseModel):
    """Model for apply correction request."""
    bit_pos: int

class TeleporterInit(BaseModel):
    """Model for teleporter initialization request."""
    bytes: tuple[tuple[int, ...], ...] | str
    sender: str
    receiver: str
    kind: str # 'MultiByte' or 'String'

def get_response(code: int, msg: str | None = None, **kwargs) -> dict:
    resp_map = {
        200: "Operation Successful. {msg}",
        220: "QTVP Network Server backend Processes info retrieved.",
        
        400: "No such backend with id: {id} found.",
        401: "Backend not initialized",
        402: "Circuit already executed. Please re-initialize the backend.",

        450: "Teleporter already initialized. Please reset before initializing a new one.",
        451: "Invalid teleporter kind specified.",
        452: "Invalid byte data provided for teleporter {kind}.",
        453: "Teleporter not initialized.",
        454: "No teleported data available.",
        455: "Teleporter data already retrieved. Please reset before teleporting new data.",
    }

    return {
        "status": code,
        "msg": msg or resp_map[code].format(**kwargs)
    }

def handle_response(response: Resp, returnValue: str | None = None) -> Any:
    response.raise_for_status()
    data = response.json()
    if data['status'] != 200:
        raise RuntimeError(data['msg'])
    if returnValue:
        return data[returnValue]