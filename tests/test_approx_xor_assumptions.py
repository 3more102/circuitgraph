import unittest
from unittest.mock import patch
from pathlib import Path
from itertools import product
import circuitgraph as cg


def count_dimacs(text):
    """Strict small-instance extended-DIMACS projected model count."""
    lines = text.splitlines()
    sample = list(map(int, lines[0].split()[2:-1]))
    _, _, n, nclauses = lines[1].split()
    clauses = lines[2:]
    assert len(clauses) == int(nclauses)
    projected = set()
    for values in product((False, True), repeat=int(n)):
        def bit(v):
            return values[abs(v)-1] == (v > 0)
        def sat(clause):
            parity = clause.startswith("x")
            literals = tuple(map(int, clause.lstrip("x").split()[:-1]))
            return (sum(bit(v) for v in literals) % 2 == 1
                    if parity else any(bit(v) for v in literals))
        if all(sat(c) for c in clauses):
            projected.add(tuple(values[i-1] for i in sample))
    return len(projected)


def count(c, assumptions):
    def strict_runner(args, stdout, **kwargs):
        stdout.write(f"s mc {count_dimacs(Path(args[-1]).read_text())}\n")
    with patch("shutil.which", return_value="approxmc"), patch(
            "subprocess.run", side_effect=strict_runner):
        return cg.sat.approx_model_count(c, assumptions=assumptions,
                                         use_xor_clauses=True)


class TestApproxXorAssumptions(unittest.TestCase):
    def test_optional_assumptions_and_header_count(self):
        for gate in ("xor", "xnor"):
            c = cg.Circuit()
            c.add("a", "input")
            c.add("b", "input")
            c.add("p", gate, fanin=["a","b"], output=True)
            for assumptions in (None, {}, {"a": True}, {"p": True},
                                {"p": False}, {"a": False,"p": True},
                                {"a":False,"b":False,"p":False},
                                {"a":False,"b":False,"p":True}):
                with self.subTest(gate=gate, assumptions=assumptions):
                    expect = cg.sat.model_count(c, assumptions)
                    self.assertEqual(count(c, assumptions), expect)
