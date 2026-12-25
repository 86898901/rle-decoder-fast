import sys


def decode(data):
    if not data:
        return b''

    # Amortize the table setup only on long, fixed-width input.
    if (len(data) >= 512 and len(data) % 2 == 0
            and data[1::2].isdigit() and data[::2].isalpha()):
        runs = [None] * 97 + [
            [None] * 48 + [chr(c) * n for n in range(10)]
            for c in range(97, 123)
        ]
        # Both zip arguments advance the same iterator, two bytes at a time.
        it = iter(data)
        return ''.join([runs[c][n] for c, n in zip(it, it)]).encode()

    letters = b'abcdefghijklmnopqrstuvwxyz'
    table = [None] * 97 + [bytes((c,)) for c in letters]
    out = bytearray()
    char = b''
    count = 0
    for value in data:
        if value >= 97:
            out.extend(char * count)
            char = table[value]
            count = 0
        else:
            count = count * 10 + value - 48
    out.extend(char * count)
    return out


if __name__ == '__main__':
    sys.stdout.buffer.write(decode(sys.stdin.buffer.readline().rstrip()))
