# Encryption module for Encoding messages
# This module uses simple XOR Encoding, but when combined with
# Quantum Teleportation, it becomes hard to break the data transmitted
import random

def encrypt(data: str) -> tuple[int, str]:
    offset = random.randint(1, 64)
    return offset, ''.join([chr(ord(c) ^ (offset + i)) for i, c in enumerate(data)])

def decrypt(data: str, offset: int) -> str:
    return ''.join([chr(ord(c) ^ (offset + i)) for i, c in enumerate(data)])
