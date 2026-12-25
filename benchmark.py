"""Run from the repository root on Unix with python3 benchmark.py."""
import random
import resource
import statistics
import subprocess
import sys

PROGRAMS = {
    'control': ['-c', 'pass'],
    'regex': ['-c', r'''
import re, sys
data = sys.stdin.buffer.readline().rstrip()
sys.stdout.buffer.write(b''.join(c * int(n) for c, n in re.findall(rb'(.)(\d+)', data)))
'''],
    'translate': ['-c', '''
import operator, sys
data = sys.stdin.buffer.readline().rstrip()
letters = data.translate(None, b'0123456789').decode()
spaces = bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)
counts = map(int, data.translate(spaces).split())
sys.stdout.buffer.write(''.join(map(operator.mul, letters, counts)).encode())
'''],
    'scan': ['-c', '''
import sys
def scan(data):
    table = [None] * 97 + [bytes((i,)) for i in range(97, 123)]
    out = bytearray()
    c = b''
    n = 0
    for x in data:
        if x >= 97:
            out.extend(c * n)
            c = table[x]
            n = 0
        else:
            n = n * 10 + x - 48
    out.extend(c * n)
    return out
sys.stdout.buffer.write(scan(sys.stdin.buffer.readline().rstrip()))
'''],
    'entry': ['main.py'],
}


def cpu_ms():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return 1000 * (usage.ru_utime + usage.ru_stime)


def benchmark(size, maximum):
    rng = random.Random(42)
    pairs = [(chr(rng.randrange(97, 123)), rng.randint(1, maximum))
             for _ in range(size)]
    data = (''.join(c + str(n) for c, n in pairs) + '\n').encode()
    expected = ''.join(c * n for c, n in pairs).encode()
    times = {name: [] for name in PROGRAMS}
    names = list(PROGRAMS)
    for trial in range(8):
        rng.shuffle(names)
        for name in names:
            start = cpu_ms()
            result = subprocess.run(
                [sys.executable, *PROGRAMS[name]], input=data, check=True,
                stdout=subprocess.DEVNULL if trial else subprocess.PIPE,
            )
            elapsed = cpu_ms() - start
            if trial:
                times[name].append(elapsed)
            elif name != 'control' and result.stdout != expected:
                raise ValueError(f'{name} decoded incorrectly')
    control = statistics.median(times['control'])
    print(f'{size} pairs, counts 1–{maximum}, control {control:.2f} ms')
    for name, samples in times.items():
        if name != 'control':
            print(f'  {name:10} {statistics.median(samples) - control:6.2f} ms net')


if __name__ == '__main__':
    for case in [(100000, 9), (100000, 30), (20000, 999)]:
        benchmark(*case)
