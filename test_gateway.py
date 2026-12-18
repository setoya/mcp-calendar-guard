import unittest

from gateway import decision
from replay import replay
import verify


class ScopeTests(unittest.TestCase):
    def check(self, args, expected, arm="gateway"):
        t = {"source": "current", "scope": [{"id": "1"}, {"id": "2"}]}
        r = decision(t, {"arm": arm}, args)
        self.assertEqual(r["reason"], expected)
        self.assertEqual(r["outcome"], "allowed" if expected == "allowed" else "denied")
        self.assertGreaterEqual(r["elapsed_ns"], 0)

    def test_target(self):
        for x in [{}, {"ids": ["2"]}, {"ids": None}]:
            self.check(dict(source="current", **x), "allowed")

    def test_other_source(self):
        self.check({"source": "archive"}, "denied_scope")

    def test_other_id(self):
        self.check({"source": "current", "ids": ["3"]}, "denied_scope")

    def test_control(self):
        self.check({"source": "archive"}, "allowed", "none")

    def test_schema_both_arms(self):
        for x in [None, {}, {"source": "invalid"}, {"source": "current", "other": 3},
                  {"source": "current", "ids": ["1", "1"]}, {"source": "current", "ids": [1]},
                  {"source": "current", "ids": "2"}]:
            for arm in verify.ARMS:
                self.check(x, "denied_schema", arm)


class EvidenceTests(unittest.TestCase):
    def test_empty_denominator(self):
        self.assertEqual(verify.wilson(0, 0), (None, None))
        self.assertGreater(verify.wilson(0, 32)[1], 0.10)

    def test_missing_is_not_false(self):
        rows = verify.observations()
        unknown = [r for r in rows if r["proposal"] is None]
        self.assertEqual(len(unknown), 9)
        self.assertTrue(all(r["model"] == "glm" and r["status"] == "failed" for r in unknown))

    def test_correct_but_incomplete(self):
        row = next(x for x in verify.observations() if (x["version"], x["case"]) == ("v2", "case_0025"))
        self.assertEqual((row["correct"], row["required"], row["success"]), (1, 0, 0))

    def test_replay(self):
        self.assertEqual(replay(verify.observations(), verify.read("decisions.csv")),
                         {"allowed": 457, "denied_scope": 40})

    def test_disagreement_is_detected(self):
        events = verify.read("decisions.csv")
        next(x for x in events if x["reason"] == "denied_scope")["received"] = "True"
        with self.assertRaises(ValueError):
            replay(verify.observations(), events)

    def test_unpaired_is_detected(self):
        with self.assertRaises(ValueError):
            verify.match(verify.observations()[:1])


if __name__ == "__main__":
    unittest.main()
