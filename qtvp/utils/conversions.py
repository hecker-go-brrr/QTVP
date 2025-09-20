# Utility functions to convert data from and to base 4 numerals

def to_base4(value: int) -> list[int]:
    res = []
    while value > 0:
        res.insert(0, value % 4)
        value //= 4
    return res

def from_base4(b4_syms: tuple[int, ...]) -> int:
    return sum([x*4**i for i, x in enumerate(b4_syms[::-1])])

def as_bytes(value: list[int]) -> list[tuple[int, ...]]:
    pad_factor = -len(value) % 4
    if pad_factor != 0:
        value = [0] * pad_factor + value
        print(value)
    return [tuple(value[i:i+4]) for i in range(0, len(value), 4)]

def as_byte(value: list[int]) -> tuple[int, ...]:
    pad_factor = -len(value) % 4
    if pad_factor != 0:
        for _ in range(pad_factor):
            value.insert(0, 0)
    return tuple(value)
