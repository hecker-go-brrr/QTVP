# Implementation of Teleportation of Multiple Qubits
from ..utils import conversions as conv
from .backend import *

class QubitTeleporter:
    def __init__(self, data: tuple[int, ...], sender: str, receiver: str, backend=LocalBackend) -> None:
        self.data = data
        self.n_bytes = len(data)
        self.backend = backend(self.n_bytes, sender, receiver)

    def encode_data(self) -> None:
        for i, d in enumerate(self.data):
            self.backend.write_data(d, i)

    def apply_correction(self) -> None:
        for i in range(self.n_bytes):
            self.backend.apply_correction(i)

    def measure_value(self) -> None:
        self.backend.measure_recv()
    
    def teleport(self, debug=False) -> tuple[int, ...]:
        self.backend.create_bell_pairs()
        self.encode_data()
        self.backend.transmit_cbits()
        self.apply_correction()
        self.measure_value()

        #self.display_circuit(show_output=False, save_image=True)
        values = self.backend.execute()

        if debug:
            print("Post measurement stats:")
            for i, v in enumerate(values):
                print("-"*20)
                print(f"Original value: {self.data[i]}")
                print(f"Received value: {v}")

        return values
    
    def display_circuit(self, show_output=True, save_image=False, tag = '') -> None:
        self.backend.display_circuit(show_output=show_output, save_image=save_image, tag=tag)

class RawByteTeleporter(QubitTeleporter):
    def __init__(self, byte: tuple[int, ...], sender: str, receiver: str, backend=LocalBackend) -> None:
        self.__rawbyte = byte
        super().__init__(byte, sender, receiver, backend)

    def teleport(self, debug=False) -> tuple[int, ...]:
        values = super().teleport(debug)
        if debug:
            print("*-*"*30)
            print(f"Original raw byte: {self.__rawbyte!r}")
            print(f"Received raw byte: {values!r}")
        return values

class ByteTeleporter(RawByteTeleporter):
    def __init__(self, byte: str, sender: str, receiver: str, backend=LocalBackend) -> None:
        self.byte = byte
        data = conv.as_byte(conv.to_base4(ord(byte)))
        super().__init__(data, sender, receiver, backend)

    def teleport(self, debug=False) -> str:
        values = super().teleport(debug)
        rv = chr(conv.from_base4(values))
        if debug:
            print("="*30)
            print(f"Original byte: {self.byte!r}")
            print(f"Received byte: {rv!r}")
        return rv
    
class MultiByteTeleporter:
    def __init__(self, bytes: tuple[tuple[int, ...], ...], sender: str, receiver: str, backend=LocalBackend) -> None:
        self.bytes = bytes
        self.teleporters = [RawByteTeleporter(byte, sender, receiver, backend) for byte in bytes]

    def teleport(self, debug=False) -> tuple[tuple[int, ...], ...]:
        values = [teleporters.teleport(debug) for teleporters in self.teleporters]
        ret_bytes = tuple(values)
        if debug:
            print('*'*50)
            print("Post measurement stats:")
            print(f"Sent MultiByte: {self.bytes!r}")
            print(f"Received MultiByte: {ret_bytes!r}")
        return ret_bytes

    def display_circuit(self, show_output=True, save_image=False) -> None:
        for i, t in enumerate(self.teleporters, start=1):
            t.backend.display_circuit(tag=str(i), show_output=show_output, save_image=save_image)

class StringTeleporter:
    def __init__(self, string: str, sender: str, receiver: str, backend=LocalBackend) -> None:
        self.string = string
        self.teleporters = [ByteTeleporter(c, sender, receiver, backend) for c in string]

    def teleport(self, debug=False) -> str:
        values = [teleporters.teleport(debug) for teleporters in self.teleporters]
        ret_s = ''.join(values)
        if debug:
            print('*'*50)
            print("Post measurement stats:")
            print(f"Sent string: {self.string}")
            print(f"Received string: {ret_s}")
        return ret_s

    def display_circuit(self, show_output=True, save_image=False) -> None:
        for i, t in enumerate(self.teleporters, start=1):
            t.backend.display_circuit(tag=str(i) + self.string[i-1], show_output=show_output, save_image=save_image)
