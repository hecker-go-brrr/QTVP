# Implementation of Teleportation of Multiple Qubits
from .backend import *

class QubitTeleporter:
    def __init__(self, data: tuple[int], sender: str, receiver: str, backend=LocalBackend) -> None:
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
    
    def teleport(self) -> None:
        self.backend.create_bell_pairs()
        self.encode_data()
        self.backend.transmit_cbits()
        self.apply_correction()
        self.measure_value()

        values = self.backend.execute()

        for i, v in enumerate(values):
            print("Post measurement stats:")
            print(f"Original value: {self.data[i]}")
            print(f"Received value: {v}")
