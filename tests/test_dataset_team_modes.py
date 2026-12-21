import importlib.util
from pathlib import Path

import numpy as np


SCRIPT = Path(__file__).parents[1] / "scripts" / "generate_hdf5_dataset.py"
SPEC = importlib.util.spec_from_file_location("dataset_generator", SCRIPT)
GEN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEN)


def test_mixed_and_random_swap_policy_ids_and_seeds():
    rows = GEN.make_team_assignments("random-swap", 200, 3, 5, 818, random_slots=1)
    ids = GEN.assignment_policy_ids(rows, ["s1010", "s13", "s2020", "s2602", "s68"])
    assert all(len(row) == 3 and row.count("random") == 1 for row in ids)
    assert {value for row in ids for value in row if value != "random"} <= {
        "s1010", "s13", "s2020", "s2602", "s68"
    }
    assert GEN.seeds_are_disjoint(range(1_000_000, 1_000_200), {10, 999_999})
    assert not GEN.seeds_are_disjoint([1_000_001], {1_000_001})


def test_random_agent_samples_uniform_action_ids():
    agent = GEN.DummyAgent("random")
    samples = np.asarray([agent.predict({}, deterministic=False)[0] for _ in range(6000)]).reshape(-1)
    counts = np.bincount(samples.astype(int), minlength=6)
    assert counts.shape == (6,)
    assert np.all(np.abs(counts / counts.sum() - 1 / 6) < 0.025), counts


if __name__ == "__main__":
    test_mixed_and_random_swap_policy_ids_and_seeds()
    test_random_agent_samples_uniform_action_ids()
    print("PASS team assignments, policy_id slots, seed disjointness, and uniform random actions")
