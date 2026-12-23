# =============================================================================
# Project     : Vendor Evaluation Matrix
# File        : test_vendor_matrix.py
# Description : Unit tests for best vendor selection.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test best vendor selection using technical qualification and weighted scores."""

import unittest

from vendor_evaluation_matrix_v3 import find_best_vendor


class TestFindBestVendor(unittest.TestCase):
    def test_passed_vendor_with_zero_score_is_selected(self):
        vendors = {"alpha": {"price": 0, "delivery": 0, "quality": 0, "technical": 80}}
        _score, vendor = find_best_vendor(vendors)
        self.assertEqual(vendor, "alpha")

    def test_rejected_vendors_are_ignored(self):
        vendors = {
            "beta": {"price": 90, "delivery": 90, "quality": 90, "technical": 50}
        }
        _score, vendor = find_best_vendor(vendors)
        self.assertFalse(vendor)

    def test_highest_score_wins(self):
        vendors = {
            "alpha": {"price": 50, "delivery": 50, "quality": 50, "technical": 80},
            "gamma": {"price": 90, "delivery": 80, "quality": 70, "technical": 75},
        }
        _score, vendor = find_best_vendor(vendors)
        self.assertEqual(vendor, "gamma")


if __name__ == "__main__":
    unittest.main()
