"""Regression: unroll uses the actual collision-safe names in its I/O map."""
import itertools
import unittest
import circuitgraph as cg


class TestUnrollNames(unittest.TestCase):
    def test_collision_safe_state_and_data_connections(self):
        for collision in ("q_frame_0", "q_frame_1", "d_frame_0",
                          "d_frame_1", "x_frame_1", "o_frame_2"):
            with self.subTest(collision=collision):
                c = cg.Circuit()
                c.add("q", "input")
                c.add("x", "input")
                c.add("d", "xor", fanin=["q", "x"], output=True)
                c.add("o", "buf", fanin="q", output=True)
                c.add(collision, "buf", fanin="d")
                uc, mapping = cg.tx.unroll(c, 3, {"d": "q"}, prefix="frame")
                self.assertEqual(set(uc.inputs()),
                                 {mapping["q"][0], *mapping["x"]})
                for initial, *data in itertools.product([False, True], repeat=4):
                    assump = {mapping["q"][0]: initial}
                    assump.update(zip(mapping["x"], data))
                    result = cg.sat.solve(uc, assumptions=assump)
                    self.assertTrue(result)
                    q = initial
                    for itr, x in enumerate(data):
                        self.assertEqual(result[mapping["o"][itr]], q)
                        q ^= x
                        self.assertEqual(result[mapping["d"][itr]], q)
