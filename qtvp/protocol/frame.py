# Implementation of QTVP Protocol
from . import encryption as endec
from .header import decode_header
from ..core.teleporter import MultiByteTeleporter
from ..utils import conversions as conv

class QTVPFrame:
    def __init__(self, data: str, sender: str, receiver: str) -> None:
        assert len(data) < 256

        self.original_data = data
        self.sender = sender
        self.receiver = receiver
        self.data_len = len(data)
        self.offset, self.data = endec.encrypt(data)
        self.dlen = conv.as_byte(conv.to_base4(self.data_len))

        self.header = (
                3, 1, 2, # MAGIC NUMBER
                0, 0, # AUTH
                *self.__encode_offset(),
                *self.dlen
        )
        self.teleporter = MultiByteTeleporter(conv.as_bytes(self.header), sender, receiver)


    def teleport_header(self, debug=False):
        rv = self.teleporter.teleport(debug=debug)
        if debug:
            print("*=*="*30)
            print(f"Original Data: {self.original_data}")
            print(f"Offset: {self.offset}, Data Length: {self.data_len}")
            print(f"Header: {self.header}")
            print(f"Teleported Header: {rv}")
            offset, dlen = decode_header(rv)
            print(f"Decoded Offset: {offset}, Decoded Data Length: {dlen}")
            print("*=*="*30)


    def __encode_offset(self) -> tuple[int, ...]:
        offset_byte = conv.as_byte(conv.to_base4(self.offset))
        return offset_byte[1:]

