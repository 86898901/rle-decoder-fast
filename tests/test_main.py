import random
import subprocess
import sys
import unittest
from pathlib import Path

ENTRY = Path(__file__).resolve().parents[1] / 'main.py'


class DecoderTests(unittest.TestCase):
    def check(self, encoded, expected):
        result = subprocess.run(
            [sys.executable, ENTRY], input=encoded, capture_output=True, check=True
        )
        self.assertEqual(result.stdout, expected)
        self.assertEqual(result.stderr, b'')

    def test_examples(self):
        for data, expected in [
            (b'a3b2c1\n', b'aaabbc'),
            (b'z1', b'z'),
            (b'a12b103c2\r\n', b'a' * 12 + b'b' * 103 + b'cc'),
            (b'x01x002', b'xxx'),
            (b'', b''),
            (b'\n', b''),
            (b'b2\na3\n', b'bb'),
        ]:
            with self.subTest(data=data):
                self.check(data, expected)

    def test_long_lines(self):
        for size in (255, 256, 50000):
            rng = random.Random(size)
            pairs = [(chr(rng.randrange(97, 123)), rng.randint(1, 9))
                     for _ in range(size)]
            data = ''.join(c + str(n) for c, n in pairs).encode()
            expected = ''.join(c * n for c, n in pairs).encode()
            self.check(data, expected)
            for n in (12, 123):
                self.check(data + f'z{n}\n'.encode(), expected + b'z' * n)

    def test_mixed(self):
        rng = random.Random(42)
        pairs = [(chr(rng.randrange(97, 123)), rng.randint(1, 999))
                 for _ in range(10000)]
        self.check(''.join(c + str(n) for c, n in pairs).encode(),
                   ''.join(c * n for c, n in pairs).encode())
