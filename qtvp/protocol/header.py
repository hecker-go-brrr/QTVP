# The Header Encoding and Decoding for QTVP Protocol
from ..utils import conversions as conv
import itertools

def decode_header(header: tuple[tuple[int, ...], ...]) -> tuple[int, int]:
    assert len(header) == 3
    assert all(len(row) == 4 for row in header)
    flat_hdr = list(itertools.chain(*header))
    assert flat_hdr[:3] == [3, 1, 2]  # MAGIC NUMBER
    # AUTH is ignored for now [3:5]
    offset = conv.from_base4(flat_hdr[5:8])
    dlen = conv.from_base4(flat_hdr[8:12])
    return offset, dlen
