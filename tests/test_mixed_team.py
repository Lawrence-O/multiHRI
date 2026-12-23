import unittest

from oai_agents.common.mixed_team import cyclic_partner_ids


class CyclicPartnerIdsTest(unittest.TestCase):
    def test_n3_uses_next_two_distinct_members_and_is_seeded(self):
        ids = [13, 68, 1010, 2020, 2602]
        partners = cyclic_partner_ids(ids, 1010, team_size=3, seed=91)
        self.assertEqual(set(partners), {2020, 2602})
        self.assertEqual(partners, cyclic_partner_ids(ids, 1010, 3, 91))
        self.assertEqual(set(cyclic_partner_ids(ids, 13, 3, 91)), {68, 1010})

    def test_n5_wraps_four_member_pool_once_to_focal(self):
        ids = [13, 1010, 2020, 2602]
        partners = cyclic_partner_ids(ids, 1010, team_size=5, seed=12)
        self.assertEqual(len(partners), 4)
        self.assertEqual(set(partners), set(ids))
        self.assertEqual(partners.count(1010), 1)

    def test_invalid_population_and_team_size_are_rejected(self):
        with self.assertRaises(ValueError):
            cyclic_partner_ids([13, 13], 13, 3, 0)
        with self.assertRaises(ValueError):
            cyclic_partner_ids([13, 68], 1010, 3, 0)
        with self.assertRaises(ValueError):
            cyclic_partner_ids([13, 68], 13, 1, 0)

if __name__ == "__main__":
    unittest.main()
