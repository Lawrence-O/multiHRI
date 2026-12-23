"""Deterministic cyclic partner assignment for mixed-policy MEP training."""

import random
from typing import Hashable, List, Sequence


def cyclic_partner_ids(
    population_ids: Sequence[Hashable],
    focal_id: Hashable,
    team_size: int,
    seed: int,
) -> List[Hashable]:
    """Return shuffled cyclic partners for one focal policy.

    The population is sorted before cycling. N3 with five members gets the
    next two distinct identities. N5 with four members wraps once, so the
    focal identity appears once among its four teammate slots.
    """
    members = sorted(population_ids)
    if len(members) < 2 or len(set(members)) != len(members):
        raise ValueError("population_ids must contain at least two unique IDs")
    if focal_id not in members:
        raise ValueError("focal_id must belong to population_ids")
    if team_size < 2:
        raise ValueError("team_size must be at least two")

    focal_index = members.index(focal_id)
    partners = [members[(focal_index + offset) % len(members)]
                for offset in range(1, team_size)]
    random.Random(seed).shuffle(partners)
    return partners
