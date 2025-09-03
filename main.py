# Sample Code to teleport a single Qubit
from qtvp.core.teleporter import QubitTeleporter

if __name__ == '__main__':
    data = int(input("Enter data(0-3): "))
    teleporter = QubitTeleporter((data,), 'sender', 'receiver')
    teleporter.teleport()
    teleporter.backend.display_circuit(save_image=True)
