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


def get_response(code: int, msg: str | None = None, **kwargs) -> dict:
    resp_map = {
        200: "Operation Successful. {msg}",
        220: "QTVP Network Server backend Processes info retrieved.",
        
        400: "No such backend with id: {id} found.",
        401: "Backend not initialized",
        402: "Circuit already executed. Please re-initialize the backend.",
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