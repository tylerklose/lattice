"""Every feasible forced combination appears in the output, whatever the seed (fixed in engine 0.2.0)."""
import random
import unittest

from lattice.formatters import _named_rows
from lattice.ipog import generate_covering_array
from lattice.parser import parse_model_data


def random_model(rng):
    n = rng.randint(3, 6)
    params = {f"p{i}": [f"v{j}" for j in range(rng.randint(2, 4))] for i in range(n)}
    forced = []
    for _ in range(rng.randint(1, 4)):
        names = rng.sample(list(params), rng.randint(2, n))
        forced.append({name: rng.choice(params[name]) for name in names})
    constraints = [{"type": "forced", "assignments": [{"parameter": k, "value": v} for k, v in f.items()]}
                   for f in forced]
    return {"parameters": params, "constraints": constraints}, forced


class ForcedRowsAlwaysAppear(unittest.TestCase):
    def test_the_reported_model_at_the_seeds_that_dropped_a_row(self):
        params = {"p0": ["v0", "v1", "v2", "v3"], "p1": ["v0", "v1"], "p2": ["v0", "v1", "v2", "v3"],
                  "p3": ["v0", "v1", "v2"], "p4": ["v0", "v1", "v2", "v3"]}
        forced = [{"p3": "v1", "p4": "v3", "p0": "v2", "p2": "v3"}, {"p2": "v1", "p0": "v3", "p1": "v0"},
                  {"p0": "v0", "p3": "v2", "p4": "v1"}, {"p4": "v1", "p3": "v2", "p2": "v0", "p0": "v3", "p1": "v1"}]
        data = {"parameters": params, "constraints": [
            {"type": "forced", "assignments": [{"parameter": k, "value": v} for k, v in f.items()]} for f in forced]}
        for seed in (7, 13, 23, 24):
            self.assert_all_forced(data, forced, seed)

    def test_random_models_and_seeds(self):
        rng = random.Random(9359)
        for _ in range(25):
            data, forced = random_model(rng)
            for seed in range(20):
                self.assert_all_forced(data, forced, seed)

    def assert_all_forced(self, data, forced, seed):
        model = parse_model_data(data)
        rows = _named_rows(model, generate_covering_array(model, seed=seed))
        for f in forced:
            self.assertTrue(any(all(r[k] == v for k, v in f.items()) for r in rows),
                            f"seed {seed}: forced {f} missing")


if __name__ == "__main__":
    unittest.main()
