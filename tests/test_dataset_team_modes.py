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
    assert all(row[0] != "random" for row in ids)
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


def test_random_slot_validation_only_applies_to_random_swap():
    self_play = GEN.make_team_assignments("self-play", 2, 1, 1, 7, random_slots=1)
    mixed = GEN.make_team_assignments("mixed", 2, 2, 2, 7, random_slots=0)
    assert self_play == [[0], [0]]
    assert len(mixed) == 2 and all(len(row) == 2 for row in mixed)
    try:
        GEN.make_team_assignments("random-swap", 1, 1, 2, 7, random_slots=1)
    except ValueError:
        pass
    else:
        raise AssertionError("random-swap accepted every slot as random")


def test_random_swap_never_replaces_focal_slot():
    rows = GEN.make_team_assignments("random-swap", 1000, 5, 4, 19, random_slots=2)
    assert all(row[0] >= 0 and row.count(-1) == 2 for row in rows)
    assert {slot for row in rows for slot in range(1, 5) if row[slot] == -1} == {1, 2, 3, 4}


def test_recorded_joint_action_uses_post_override_actions():
    class Env:
        prev_actions = [(0, 0), (1, 0)]  # action actually applied after override

        @staticmethod
        def get_joint_action():
            return [(0, 0), (0, 0)]  # original policy proposal

    assert GEN.recorded_joint_action(Env()) == [(0, 0), (1, 0)]


if __name__ == "__main__":
    test_mixed_and_random_swap_policy_ids_and_seeds()
    test_random_agent_samples_uniform_action_ids()
    test_random_slot_validation_only_applies_to_random_swap()
    test_random_swap_never_replaces_focal_slot()
    test_recorded_joint_action_uses_post_override_actions()
    print("PASS team assignments, random-swap focal slot, applied actions, seed disjointness, and uniform random actions")


def test_dataset_generator_anti_stuck_override_defaults_off(monkeypatch):
    import sys
    monkeypatch.setattr(sys, "argv", ["generate_hdf5_dataset.py", "--checkpoint", "dummy"])
    assert GEN.parse_args().anti_stuck_override is False
    monkeypatch.setattr(sys, "argv", ["generate_hdf5_dataset.py", "--checkpoint", "dummy", "--anti-stuck-override"])
    assert GEN.parse_args().anti_stuck_override is True


def test_recorded_action_equals_executed_action_when_override_off():
    from types import SimpleNamespace
    from oai_agents.gym_environments.base_overcooked_env import OvercookedGymEnv

    env = SimpleNamespace(
        anti_stuck_override=False,
        prev_state=None,
        state=object(),
        prev_actions=None,
    )
    proposed = [(0, 0), (1, 0), (0, 1)]
    executed = OvercookedGymEnv._apply_eval_anti_stuck_override(env, list(proposed))
    env.prev_actions = executed  # BaseEnv.step records this post-override value.
    assert executed == proposed
    assert GEN.recorded_joint_action(env) == executed


def test_eval_environment_override_defaults_off():
    import inspect
    from oai_agents.gym_environments.base_overcooked_env import OvercookedGymEnv
    assert inspect.signature(OvercookedGymEnv.__init__).parameters["anti_stuck_override"].default is False
