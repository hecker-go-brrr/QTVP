# Sample Code to teleport a string using QTVP Protocol
import sys, random

from qtvp.protocol.frame import QTVPFrame
from qtvp.protocol.header import echo_header_resp, decode_header
from qtvp.protocol import encryption as endec
from qtvp.core.backend import RealTimeBackend

# A Sample Teleportation Process between 2 parties, namely
# Alice (Sender) and Bob (Receiver)
if __name__ == '__main__':
    ipAddr = input("Enter IP Address: ")
    backend = lambda *args: RealTimeBackend(*args, url=f"http://{ipAddr}:8000")

    # from qtvp.core.backend import LocalBackend
    # backend = LocalBackend

    pswd = random.randint(0, 15)

    # Sample Data to Teleport by Alice
    data = input("Enter a string: ")
    hdr = QTVPFrame(data, pswd, 'Alice', 'Bob', backend=backend)
    print("Password for Authentication =", pswd)
    print("Teleporting Header...")
    sent_val = hdr.teleport_header()
    print("Alice teleported the header successfully.")
    hdr.teleporter.display_circuit(show_output=False, save_image=True)

    # Bob decodes the header
    print('\n', "="*30)
    print("Bob is decoding the header...")
    bobPswd, offset, dlen = decode_header(sent_val)
    print(f"Bob Decoded Offset: {offset}, Data Length: {dlen}")

    if offset is not None and dlen is not None and bobPswd == pswd:
        print("Bob is ready to receive the data... Sending ACK to Alice.")
        resp = echo_header_resp('OK', backend=backend)
    else:
        resp = echo_header_resp('ERR', backend=backend)

    print('\n', "-"*30)
    print("Alice received response from Bob...")
    if resp == 'OK':
        print("Header response OK... proceeding to data teleportation.")
        sent_data = hdr.teleport_data()
        print("Alice teleported the data successfully.")
        hdr.data_teleporter.display_circuit(show_output=False, save_image=True)
    else:
        print("Header response ERR... aborting data teleportation.")
        sys.exit(1)
    
    print('\n', "="*30)
    print("Bob is receiving the data...")
    print(f"Bob received the data: {sent_data!r}")
    print("Bob is decrypting the data...")
    original_data = endec.decrypt(sent_data, offset)
    print(f"Bob Decrypted Data: {original_data!r}")
    assert original_data == data, "Data Mismatch! Teleportation Failed."
