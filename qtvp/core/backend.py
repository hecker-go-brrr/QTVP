# The Base class for Quantum Backend Circuit
from qiskit import QuantumRegister, ClassicalRegister, QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
import requests as req

class BaseBackend(ABC):
    """Abstract base for backend implementations. Subclasses must provide
    the instance variables and implement the core quantum workflow methods.
    """

    @abstractmethod
    def write_data(self, value: int, bit_pos: int) -> None:
        """Prepare sender data qubit(s) according to the encoding value."""
        raise NotImplementedError

    @abstractmethod
    def create_bell_pairs(self) -> None:
        """Create entangled Bell pairs between sender and receiver."""
        raise NotImplementedError

    @abstractmethod
    def transmit_cbits(self) -> None:
        """Measure sender qubits and store classical bits for transmission."""
        raise NotImplementedError

    @abstractmethod
    def apply_correction(self, bit_pos: int) -> None:
        """Apply corrections on receiver side conditioned on transmitted cbits."""
        raise NotImplementedError

    @abstractmethod
    def measure_recv(self) -> None:
        """Measure receiver qubits into classical registers."""
        raise NotImplementedError

    @abstractmethod
    def execute(self) -> tuple[int, ...]:
        """Run the circuit and return the decoded outcome tuple."""
        raise NotImplementedError

    @abstractmethod
    def display_circuit(self, tag: str = '', show_output: bool = True, save_image: bool = False) -> None:
        """Render or save the circuit visualization."""
        raise NotImplementedError

    def print_circuit(self) -> None:
        """Convenience: print a text diagram of the circuit if available."""
        # Provide a small concrete helper so subclasses need not reimplement
        # unless they require different behavior.
        try:
            print(self.qc.draw())
        except Exception:
            raise NotImplementedError("Subclasses should provide a printable qc or override print_circuit.")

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
        self.executed_circuit = False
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
        self.executed_circuit = True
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
    def __init__(self, n_bits: int, sender: str, receiver: str, url: str) -> None:
        self.url = url
        payload = {
            'n_bits': n_bits,
            'sender': sender,
            'receiver': receiver,
        }
        response = req.post(url + '/init', json=payload)
        response.raise_for_status()
        self.id = response.json()['id']
    
    def write_data(self, value: int, bit_pos: int) -> None:
        payload = {
            'value': value,
            'bit_pos': bit_pos,
        }
        response = req.post(f"{self.url}/backend/{self.id}/write_data/", json=payload)
        response.raise_for_status()
        status = response.json()['status']
        if "Error" in status:
            raise RuntimeError(status)
    
    def create_bell_pairs(self) -> None:
        response = req.post(f"{self.url}/backend/{self.id}/create_bell_pairs/")
        response.raise_for_status()
        status = response.json()['status']
        if "Error" in status:
            raise RuntimeError(status)
    
    def transmit_cbits(self) -> None:
        response = req.post(f"{self.url}/backend/{self.id}/transmit_cbits/")
        response.raise_for_status()
        status = response.json()['status']
        if "Error" in status:
            raise RuntimeError(status)
    
    def apply_correction(self, bit_pos: int) -> None:
        payload = {
            'bit_pos': bit_pos,
        }
        response = req.post(f"{self.url}/backend/{self.id}/apply_correction/", json=payload)
        response.raise_for_status()
        status = response.json()['status']
        if "Error" in status:
            raise RuntimeError(status)
    
    def measure_recv(self) -> None:
        response = req.post(f"{self.url}/backend/{self.id}/measure_recv/")
        response.raise_for_status()
        status = response.json()['status']
        if "Error" in status:
            raise RuntimeError(status)
    
    def execute(self) -> tuple[int]:
        response = req.post(f"{self.url}/backend/{self.id}/execute/")
        response.raise_for_status()
        data = response.json()
        if "Error" in data:
            raise RuntimeError(data['Error'])
        return tuple(data['values'])
    
    def print_circuit(self) -> None:
        raise ValueError("RealTimeBackend does not support printing the circuit.")
    
    def display_circuit(self, tag='', show_output=True, save_image=False) -> None:
        response = req.get(f"{self.url}/backend/{self.id}/circuit/")
        response.raise_for_status()
        if response.headers['Content-Type'] != 'image/png':
            raise RuntimeError("Failed to retrieve circuit image.")
        
        with open(f"Circuit_{self.id}_{tag}.png", 'wb') as f:
            f.write(response.content)
        
        if show_output:
            img = plt.imread(f"Circuit_{self.id}_{tag}.png")
            plt.imshow(img)
            plt.axis('off')
            plt.show()