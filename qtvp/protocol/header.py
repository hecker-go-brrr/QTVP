# The Header Encoding and Decoding for QTVP Protocol
from ..utils import conversions as conv
from ..core.teleporter import QubitTeleporter
from ..core.backend import LocalBackend
import itertools

MSG_MAP = {
        'OK': (0, 1),
        'ERR': (0, 0),
    }

CODE_MAP = {v: k for k, v in MSG_MAP.items()}

def decode_header(header: tuple[tuple[int, ...], ...]) -> tuple[int, int]:
    assert len(header) == 3
    assert all(len(row) == 4 for row in header)
    flat_hdr = list(itertools.chain(*header))
    assert flat_hdr[:3] == [3, 1, 2]  # MAGIC NUMBER
    pswd = conv.from_base4(flat_hdr[3:5])
    offset = conv.from_base4(flat_hdr[5:8])
    dlen = conv.from_base4(flat_hdr[8:12])
    return pswd, offset, dlen

def echo_header_resp(msg = 'OK', backend = LocalBackend, debug=False) -> tuple[int, ...]:
    assert msg in MSG_MAP
    resp = MSG_MAP[msg]
    teleporter = QubitTeleporter(resp, 'Receiver', 'Sender', backend=backend)
    val = teleporter.teleport()
    teleporter.display_circuit(show_output=False, save_image=True, tag='HeaderResp')
    if debug:
        print("*D*"*30)
        print(f"Header Response: {resp} -> Teleported: {val}")
    return CODE_MAP.get(val, 'UNKNOWN')