import subprocess
import sys
import unittest
from pathlib import Path

from luhn_lab import corrections, normalize, trace

# Public payment-sandbox example, neither a real account nor an authorization test.
SANDBOX = '4242424242424242'
# Fictional, all-zero type allocation prefix. Arithmetic fixture only.
IMEI_FIXTURE = '000000001234566'
ROOT = Path(__file__).resolve().parents[1]


class LuhnTests(unittest.TestCase):
    def test_card_fixture(self):
        self.assertTrue(trace(normalize('4242 4242-4242 4242', 'card'))[2])
        self.assertFalse(trace(SANDBOX[:-1] + '3')[2])

    def test_imei_fixture_and_trace(self):
        steps, total, valid = trace(normalize(IMEI_FIXTURE, 'imei'))
        self.assertTrue(valid)
        self.assertEqual(total, 30)
        self.assertFalse(steps[-1].doubled)
        penultimate = steps[-2]
        self.assertEqual((penultimate.digit, penultimate.doubled, penultimate.raw, penultimate.contribution),
                         (6, True, 12, 3))
        self.assertEqual(steps[-1].running_sum, total)

    def test_detects_adjacent_swap_but_not_09_90(self):
        self.assertTrue(trace('380')[2])
        self.assertFalse(trace('830')[2])
        self.assertTrue(trace('091')[2])
        self.assertTrue(trace('901')[2])

    def test_correction_lists_every_position_and_does_not_guess(self):
        bad = SANDBOX[:-1] + '3'
        fixes = corrections(bad)
        self.assertEqual([f[0] for f in fixes], list(range(1, 17)))
        self.assertIn((16, 3, 2), fixes)
        for pos, old, new in fixes:
            self.assertEqual(str(old), bad[pos - 1])
            updated = bad[:pos - 1] + str(new) + bad[pos:]
            self.assertTrue(trace(updated)[2])
        self.assertEqual(corrections(SANDBOX), [])

    def test_shape_validation(self):
        for text, mode in [('1234', 'card'), ('1' * 16, 'imei'), ('4' * 12 + '٢', 'card'),
                           ('4' * 12 + 'x', 'card')]:
            with self.subTest(text=text, mode=mode), self.assertRaises(ValueError):
                normalize(text, mode)

    def test_cli_verdict_and_candidate_output(self):
        bad = SANDBOX[:-1] + '3'
        for action, expected in [('trace', 1), ('correct', 0)]:
            p = subprocess.run([sys.executable, str(ROOT / 'luhn_lab.py'), action, 'card'],
                               input=bad + '\n', text=True, capture_output=True)
            self.assertEqual(p.returncode, expected)
            self.assertIn('checksum fails', p.stdout)
            if action == 'correct':
                self.assertIn('Position 16: 3 -> 2', p.stdout)


if __name__ == '__main__':
    unittest.main()
