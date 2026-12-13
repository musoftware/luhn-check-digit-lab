"""Trace a Luhn checksum on synthetic examples only."""
import argparse
from getpass import GetPassWarning, getpass
import re
import sys
from dataclasses import dataclass
import warnings


@dataclass(frozen=True)
class Step:
    position: int
    digit: int
    doubled: bool
    raw: int
    contribution: int
    running_sum: int


def normalize(text, mode):
    if mode not in {'card', 'imei'}:
        raise ValueError('Unknown format')
    clean = text.replace(' ', '').replace('-', '')
    if not re.fullmatch(r'[0-9]+', clean):
        raise ValueError('Use ASCII digits, with optional spaces or hyphens')
    if mode == 'imei' and len(clean) != 15:
        raise ValueError('IMEI mode requires 15 digits')
    if mode == 'card' and not 13 <= len(clean) <= 19:
        raise ValueError('Card-length mode requires 13 to 19 digits')
    return clean


def contribution(digit, doubled):
    raw = digit * 2 if doubled else digit
    return raw - 9 if raw > 9 else raw


def trace(digits):
    total = 0
    steps = []
    for i, char in enumerate(digits):
        digit = int(char)
        doubled = (len(digits) - i) % 2 == 0
        raw = digit * 2 if doubled else digit
        value = contribution(digit, doubled)
        total += value
        steps.append(Step(i + 1, digit, doubled, raw, value, total))
    return steps, total, total % 10 == 0


def corrections(digits):
    steps, total, valid = trace(digits)
    if valid:
        return []
    result = []
    for step in steps:
        for digit in range(10):
            if digit != step.digit and (total - step.contribution + contribution(digit, step.doubled)) % 10 == 0:
                result.append((step.position, step.digit, digit))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['trace', 'correct'])
    parser.add_argument('format', choices=['card', 'imei'])
    args = parser.parse_args(argv)
    try:
        if sys.stdin.isatty():
            # Abort rather than falling back to echo if a secure prompt isn't available.
            with warnings.catch_warnings():
                warnings.simplefilter('error', GetPassWarning)
                raw = getpass('Synthetic digits only (TRACE WILL DISPLAY DIGITS): ')
        else:
            raw = sys.stdin.readline(257).rstrip('\r\n')
        if len(raw) > 255:
            raise ValueError('Input line is too long')
        digits = normalize(raw, args.format)
    except (ValueError, EOFError, GetPassWarning) as exc:
        parser.exit(2, f'Input error: {exc}\n')

    steps, total, valid = trace(digits)
    print('Positions count from the left; the rightmost digit is not doubled.')
    print('pos  digit  doubled  raw  contribution  running sum')
    for s in steps:
        print(f'{s.position:>3}  {s.digit:>5}  {"yes" if s.doubled else "no":>7}  {s.raw:>3}'
              f'  {s.contribution:>12}  {s.running_sum:>11}')
    print(f'{total} mod 10 = {total % 10}: checksum {"passes" if valid else "fails"}.')
    if args.action == 'correct':
        if valid:
            print('No single-digit substitution is needed. A checksum pass does not prove correctness.')
        else:
            print('Each row is a separate candidate. The checksum cannot tell you which position was mistyped.')
            for position, before, after in corrections(digits):
                print(f'Position {position}: {before} -> {after}')
    return 0 if valid or args.action == 'correct' else 1


if __name__ == '__main__':
    sys.exit(main())
