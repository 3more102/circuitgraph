"""Deterministic carry-in/out and modular arithmetic regression coverage."""

import itertools

import unittest

import circuitgraph as cg


class TestAdderCarry(unittest.TestCase):
    def test_adder_carry_modes_exhaustive(self):
        for width, carry_in, carry_out in itertools.product(
            range(1, 5), (False, True), (False, True)
        ):
            with self.subTest(width=width, carry_in=carry_in, carry_out=carry_out):
                self.check_adder(width, carry_in, carry_out)

    def check_adder(self, width, carry_in, carry_out):
        """Check all operands, both carry values and the exact public interfaces."""
        adder = cg.logic.adder(width, carry_in=carry_in, carry_out=carry_out)
        expected_inputs = {
            f"{operand}_{bit}" for operand in ("a", "b") for bit in range(width)
        }
        expected_outputs = {f"out_{bit}" for bit in range(width)}
        if carry_in:
            expected_inputs.add("cin")
        if carry_out:
            expected_outputs.add("cout")
        assert adder.inputs() == expected_inputs
        assert adder.outputs() == expected_outputs

        limit = 1 << width
        for a, b, cin in itertools.product(
            range(limit), range(limit), (0, 1) if carry_in else (0,)
        ):
            assumptions = {
                f"{operand}_{bit}": bool((value >> bit) & 1)
                for operand, value in (("a", a), ("b", b))
                for bit in range(width)
            }
            if carry_in:
                assumptions["cin"] = bool(cin)
            actual = cg.sat.solve(adder, assumptions)
            assert actual is not False, (width, a, b, cin, carry_out)
            total = a + b + cin
            observed = sum(int(actual[f"out_{bit}"]) << bit for bit in range(width))
            assert observed == total % limit, (width, a, b, cin, carry_out)
            if carry_out:
                assert actual["cout"] == bool(total // limit), (width, a, b, cin)
