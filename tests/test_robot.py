"""Exercise the actual device scripts with simulated inputs on a computer."""
import ast
import hashlib
import runpy
import struct
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


class EndOfInput(Exception):
    pass


def run_board(script, frames):
    """Advance the micro:bit program by one loop for each input."""
    output = []
    inputs = iter(frames)
    state = next(inputs)

    def advance(_):
        nonlocal state
        state = next(inputs, None)
        if state is None:
            raise EndOfInput

    board = SimpleNamespace(
        button_a=SimpleNamespace(was_pressed=lambda: state == 'A'),
        button_b=SimpleNamespace(was_pressed=lambda: state == 'B'),
        display=SimpleNamespace(show=output.append, clear=lambda: output.append('')),
        uart=SimpleNamespace(init=Mock(), any=lambda: bool(state[1]),
                             read=lambda size: state[1][:size]),
        sleep=advance, running_time=lambda: state[0], pin1=1, pin2=2)
    with patch.dict(sys.modules, microbit=board):
        try:
            runpy.run_path(str(ROOT / script))
        except EndOfInput:
            return output
    raise AssertionError('Board loop ended before the inputs ran out')


def camera_helpers():
    # Load the original functions without initializing the camera or KPU.
    path = ROOT / 'task3/k210/main.py'
    tree = ast.parse(path.read_text(encoding='utf-8'))
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    scope = dict(previews={}, hash_error='', hash_log=None)
    exec(compile(tree, str(path), 'exec'), scope)
    return scope


class RobotTests(unittest.TestCase):
    def test_cycle_and_reset(self):
        self.assertEqual(run_board('task1/microbit/display_numbers.py', 'AAAAB'),
                         [1, 2, 3, 1, 2, 1])

    def test_split_and_combined_packets(self):
        frames = [(0, b'$08Y0'), (10, b'0,#$08Y01,#'), (20, b'$08Y02,#')]
        self.assertEqual(run_board('task2/microbit/face_numbers.py', frames),
                         ['-', '1', '2', '3'])

    def test_unknown_empty_and_timeout(self):
        frames = [(0, b'$08N,#'), (10, b'#'), (20, b'$08Y01,#'), (1600, b'')]
        self.assertEqual(run_board('task2/microbit/face_numbers.py', frames),
                         ['-', 'X', '', '2', '-'])

    def test_feature_encoding(self):
        digest = camera_helpers()['feature_digest']
        binary = struct.pack('<ff', 0.5, -0.25)
        expected = hashlib.sha256(binary).hexdigest()
        self.assertEqual(digest([0.5, -0.25]), expected)
        self.assertEqual(digest(binary), expected)
        with self.assertRaises(ValueError):
            digest(b'')

    def test_session_file_and_duplicate_matches(self):
        scope = camera_helpers()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'demo.txt'
            scope['new_log'] = lambda: str(path)
            with patch('builtins.print'):
                for idx in [0, 1, 1, 2, 0]:
                    scope['log_match'](idx, bytes([idx + 1]))
            expected = [hashlib.sha256(bytes([i + 1])).hexdigest() for i in range(3)]
            self.assertEqual(path.read_text().splitlines(), [
                f'ID {i}  LED {i+1}  SHA-256 {value}' for i, value in enumerate(expected)])
            self.assertEqual(scope['previews'], {i: h[:8] for i, h in enumerate(expected)})

    def test_avoid_overwriting_an_older_session(self):
        with patch('os.listdir', return_value=['p5h001.txt', 'P5H002.TXT']):
            self.assertEqual(camera_helpers()['new_log'](), '/sd/P5H003.TXT')


if __name__ == '__main__':
    unittest.main()
