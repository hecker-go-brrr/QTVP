# Implementation of QTVP Protocol
from . import encryption as endec
from .header import decode_header
from ..core.teleporter import MultiByteTeleporter, StringTeleporter
from ..core.backend import LocalBackend
from ..utils import conversions as conv

class QTVPFrame:
    def __init__(self, data: str, pswd: int, sender: str, receiver: str, backend = LocalBackend) -> None:
        assert len(data) < 256

        self.original_data = data
        self.sender = sender
        self.receiver = receiver
        self.data_len = len(data)
        self.offset, self.data = endec.encrypt(data)
        self.dlen = conv.as_byte(conv.to_base4(self.data_len))

        self.header = (
                3, 1, 2, # MAGIC NUMBER
                *self.__encode_pswd(pswd), # AUTH
                *self.__encode_offset(),
                *self.dlen
        )
        self.backend = backend
        self.teleporter = MultiByteTeleporter(conv.as_bytes(self.header), sender, receiver, backend=self.backend)
        self.data_teleporter = None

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
        return rv
    
    def teleport_data(self, debug=False):
        self.data_teleporter = StringTeleporter(self.data, self.sender, self.receiver, backend=self.backend)
        return self.data_teleporter.teleport(debug=debug)
    
    def display_circuit(self, show_output=True, save_image=False):
        self.teleporter.display_circuit(show_output=show_output, save_image=save_image)
        if self.data_teleporter:
            self.data_teleporter.display_circuit(show_output=show_output, save_image=save_image)
        else:
            print("Data teleporter not initialized. Please teleport data first.")

    def __encode_offset(self) -> tuple[int, ...]:
        offset_byte = conv.as_byte(conv.to_base4(self.offset))
        return offset_byte[1:]
    
    def __encode_pswd(self, pswd: int) -> tuple[int, ...]:
        pswd_byte = conv.as_byte(conv.to_base4(pswd))
        return pswd_byte[2:]

