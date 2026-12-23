# =============================================================================
# Project     : Number Guessing Game
# File        : test_number_guessing.py
# Description : Unit tests for guess validation, hints and attempt counting.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test guess validation, hints, winning, and attempt counting."""

import os
import sys
import unittest
from io import StringIO
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import number_guessing_game as game


class TestNumberGuessingGame(unittest.TestCase):
    # 1. Test check_guess when the guess matches the secret number
    def test_check_guess_correct(self):
        result = game.check_guess(guess=50, secret=50, attempts=3)
        self.assertTrue(result)

    # 2. Test check_guess when the guess is higher than the secret number
    def test_check_guess_too_high(self):
        result = game.check_guess(guess=75, secret=50, attempts=2)
        self.assertFalse(result)

    # 3. Test check_guess when the guess is lower than the secret number
    def test_check_guess_too_low(self):
        result = game.check_guess(guess=25, secret=50, attempts=2)
        self.assertFalse(result)

    # 4. Test input validation: non-numeric input, out-of-range numbers, then valid input
    @patch("builtins.input", side_effect=["abc", "150", "-5", "42"])
    def test_ask_guess_validation(self, mock_input):
        result = game.ask_guess("Guess: ")
        self.assertEqual(result, 42)
        # Ensure the function prompted the user 4 times until receiving valid input
        self.assertEqual(mock_input.call_count, 4)

    # 5. Test a full game scenario (winning on the second attempt)
    @patch("random.randint", return_value=70)  # Fix the secret number to 70
    @patch(
        "builtins.input", side_effect=["50", "70", "n"]
    )  # Wrong guess -> correct guess -> quit
    @patch("sys.stdout", new_callable=StringIO)  # Capture console output
    def test_full_game_win(self, mock_stdout, mock_input, mock_randint):
        game.main()
        output = mock_stdout.getvalue()
        self.assertIn("Congratulations! Correct answer.", output)
        self.assertIn("You won after 2 attempts!", output)

    @patch("builtins.input", side_effect=["0", "101", "1"])
    def test_ask_guess_rejects_outside_1_to_100(self, mock_input):
        self.assertEqual(game.ask_guess("Guess: "), 1)

    @patch("random.randint", return_value=70)
    @patch("builtins.input", side_effect=["500", "70", "n"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_out_of_range_does_not_cost_an_attempt(
        self, mock_stdout, mock_input, mock_randint
    ):
        game.main()
        self.assertIn("You won after 1 attempts!", mock_stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
