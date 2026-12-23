# =============================================================================
# Project     : Supplier Evaluation System
# File        : test_supplier_evaluation.py
# Description : Unit tests for score input validation.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test supplier score input validation and the accepted score range."""

import unittest
from unittest.mock import patch

from supplier_evaluation_system import ask_score


class TestAskScore(unittest.TestCase):
    @patch("builtins.input", side_effect=["85"])
    def test_valid_score_is_returned(self, _):
        self.assertEqual(ask_score("Score: "), 85.0)

    @patch("builtins.input", side_effect=["abc", "70"])
    def test_text_is_rejected_then_asked_again(self, _):
        self.assertEqual(ask_score("Score: "), 70.0)

    @patch("builtins.input", side_effect=["-5", "150", "50"])
    def test_out_of_range_is_rejected(self, _):
        self.assertEqual(ask_score("Score: "), 50.0)

    @patch("builtins.input", side_effect=["0", "100"])
    def test_limits_are_accepted(self, _):
        self.assertEqual(ask_score("Score: "), 0.0)
        self.assertEqual(ask_score("Score: "), 100.0)

    @patch("builtins.input", side_effect=["nan", "60"])
    def test_nan_is_rejected(self, _):
        self.assertEqual(ask_score("Score: "), 60.0)


if __name__ == "__main__":
    unittest.main()
