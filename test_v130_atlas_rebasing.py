from fractions import Fraction
from itertools import product
import unittest

import v130_atlas_rebasing as atlas


class AtlasRebasingTests(unittest.TestCase):
    def test_space_group_with_translations_and_spin_cover(self):
        for order in (4, 8):
            for k, b, i, h in product(range(4), range(order), range(order), range(8)):
                left, right = ((2, -1), i, 5), ((-1, 3), 3, h)
                rebased_product = atlas.rebase_element(atlas.multiply(left, right, k, order), b, order)
                product_after_rebasing = atlas.multiply(atlas.rebase_element(left, b, order),
                    atlas.rebase_element(right, b, order), k-b, order)
                self.assertEqual(rebased_product, product_after_rebasing)
                self.assertEqual(atlas.rebase_element(atlas.rebase_element(left, b, order), -b, order), left)
            for b in range(order):
                for vertical in range(order):
                    element = ((0, 0), vertical, 0)
                    self.assertEqual(atlas.rebase_element(element, b, order), element)

    def test_full_actions_agree_and_shears_compose(self):
        for alpha, tau, k, a, p, b in product(range(2), range(2), range(4), range(4), range(2), range(4)):
            target = atlas.rebase_tags(k, a, p, alpha, b)
            self.assertEqual(atlas.rebase_tags(*target, alpha, 1), atlas.rebase_tags(k,a,p,alpha,b+1))
            for element in (((1, 0), 0, 0), ((0, 1), 0, 0), ((0, 0), 1, 0), ((0, 0), 0, 1),
                            ((-1, 2), 1, 7)):
                self.assertEqual(atlas.total_action(element,k,a,p,alpha,tau),
                    atlas.total_action(atlas.rebase_element(element,b),*target,alpha,tau))

    def test_witnesses_classify_cups_and_descended_levels(self):
        result = atlas.classify_cups()
        self.assertEqual(result["distinct_marked_characters_on_three_probes"], 16)
        self.assertEqual(result["rebasing_invariant_levels_aa_at_tt"],
                         [[0,0,0], [1,0,1], [2,0,0], [3,0,1]])
        for order, a, t in ((4, 1, 0), (8, 2, 2), (16, 4, 12), (24, 18, 6)):
            self.assertEqual(atlas.cup_value((1,0,1),order,a,t), atlas.lens_pairing(order,a+t,a+t))
        self.assertEqual(atlas.cup_value((0,0,1),8,6,2), Fraction(1,2))
        self.assertEqual(atlas.cup_value((0,0,1),8,0,0), 0)


if __name__ == "__main__":
    unittest.main()
