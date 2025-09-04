# Sample Code to teleport a single character
from qtvp.core.teleporter import StringTeleporter

if __name__ == '__main__':
    data = input("Enter a string: ")
    teleporter = StringTeleporter(data, 'sender', 'receiver')
    teleporter.teleport(debug=True)
    teleporter.display_circuit(show_output=False, save_image=True)
