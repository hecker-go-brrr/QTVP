# Sample Code to teleport a single character
from qtvp.core.teleporter import StringTeleporter
from qtvp.protocol.header import QTVPFrame

if __name__ == '__main__':
    data = input("Enter a string: ")
    hdr = QTVPFrame(data, 'sender', 'receiver')
    hdr.teleport_header(debug=True)
    hdr.teleporter.display_circuit(show_output=False, save_image=True)
