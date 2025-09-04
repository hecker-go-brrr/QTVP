# The Base class for Quantum Backend Circuit
from qiskit import QuantumRegister, ClassicalRegister, QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt

class BaseBackend(ABC):
    pass
    # @property
    # @abstractmethod
    # def sender(self):
    #     pass
    #
    # @property
    # @abstractmethod
    # def receiver(self):
    #     pass

class LocalBackend(BaseBackend):
    def __init__(self, n_bits: int, sender: str, receiver: str) -> None:
        self.meta = {
                'sender': sender,
                'receiver': receiver,
                'n_bits': n_bits,
        }
        self.bell_states = QuantumRegister(2*n_bits)
        self.sender = {
                'data': QuantumRegister(n_bits, 'data'),
                'bell': self.bell_states[:n_bits],
                'cbits': ClassicalRegister(2*n_bits, sender),
                'xbasis': [False] * n_bits,
        }
        self.receiver = {
                'bell': self.bell_states[n_bits:],
                'cbits': ClassicalRegister(n_bits, receiver),
        }
        self.qc = QuantumCircuit(
                self.sender['data'],
                self.bell_states,
                self.sender['cbits'],
                self.receiver['cbits']
                )

    def write_data(self, value: int, bit_pos: int) -> None:
        if value == 0:
            pass
        elif value == 1:
            self.qc.x(self.sender['data'][bit_pos])
        elif value == 2:
            self.qc.h(self.sender['data'][bit_pos])
            self.sender['xbasis'][bit_pos] = True
        elif value == 3:
            self.qc.x(self.sender['data'][bit_pos])
            self.qc.h(self.sender['data'][bit_pos])
            self.sender['xbasis'][bit_pos] = True
            
        self.qc.cx(self.sender['data'][bit_pos], self.sender['bell'][bit_pos])
        self.qc.h(self.sender['data'][bit_pos])

        self.qc.barrier(label=f"Value: {value}")

    def create_bell_pairs(self) -> None:
        for i in range(self.meta['n_bits']):
            self.qc.h(self.sender['bell'][i])
            self.qc.cx(self.sender['bell'][i], self.receiver['bell'][i])
            self.qc.barrier(label=f"Pair: {i}")
        self.qc.barrier()

    def transmit_cbits(self) -> None:
        for i in range(self.meta['n_bits']):
            self.qc.measure(self.sender['data'][i], self.sender['cbits'][2*i])
            self.qc.measure(self.sender['bell'][i], self.sender['cbits'][2*i+1])
            self.qc.barrier(label=f"Measure: {i}")
        self.qc.barrier()

    def apply_correction(self, bit_pos: int) -> None:
        with self.qc.if_test((self.sender['cbits'][2*bit_pos+1], 1)):
            self.qc.x(self.receiver['bell'][bit_pos])
        with self.qc.if_test((self.sender['cbits'][2*bit_pos], 1)):
            self.qc.z(self.receiver['bell'][bit_pos])
        if self.sender['xbasis'][bit_pos]:
            self.qc.h(self.receiver['bell'][bit_pos])
        self.qc.barrier()

    def measure_recv(self) -> None:
        for i in range(self.meta['n_bits']):
            self.qc.measure(self.receiver['bell'][i], self.receiver['cbits'][i])

    def execute(self) -> tuple[int]:
        sim = AerSimulator()
        compiled = transpile(self.qc, sim)
        res = sim.run(compiled, shots=1).result()
        counts = res.get_counts(compiled)

        outcome = list(counts.keys())[0].split()[0][::-1]
        return tuple((int(x) + (2 * self.sender['xbasis'][i]) for i, x in enumerate(outcome)))

    def print_circuit(self) -> None:
        print(self.qc.draw())

    def display_circuit(self, tag='', show_output=True, save_image=False) -> None:
        self.qc.draw('mpl')
        if save_image:
            plt.savefig(f"Circuit_{self.meta['sender']}_{self.meta['receiver']}_{tag}.png")
        if show_output:
            plt.show()
        plt.close()

class RealTimeBackend(BaseBackend):
    pass
