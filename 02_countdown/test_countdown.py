# =============================================================================
# Project     : Interactive Countdown Timer
# File        : test_countdown.py
# Description : Unit tests for the interactive countdown timer functionality.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test countdown timing, input validation, and restarting or exiting."""

import unittest
from io import StringIO
from unittest.mock import patch

import interactive_countdown_timer as timer


class TestCountdownTimer(unittest.TestCase):
    # 1. Test a normal countdown from 3 and then exit
    @patch("time.sleep")  # Mock sleep so the test runs instantly without waiting
    @patch("builtins.input", side_effect=["3", "n"])  # Enter 3 -> choose 'n' to quit
    @patch("sys.stdout", new_callable=StringIO)  # Capture printed output
    def test_valid_countdown_and_exit(self, mock_stdout, mock_input, mock_sleep):
        timer.main()
        output = mock_stdout.getvalue()

        # Verify countdown numbers and completion message
        self.assertIn("Countdown: 3", output)
        self.assertIn("Countdown: 2", output)
        self.assertIn("Countdown: 1", output)
        self.assertIn("🎉 Time is up!", output)
        self.assertIn("Thanks for using the Countdown Timer!", output)

        # Verify time.sleep was called exactly 3 times
        self.assertEqual(mock_sleep.call_count, 3)

    # 2. Test invalid inputs (text, zero, negative) before entering a valid number
    @patch("time.sleep")
    @patch("builtins.input", side_effect=["abc", "0", "-5", "2", "n"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_invalid_inputs_handling(self, mock_stdout, mock_input, mock_sleep):
        timer.main()
        output = mock_stdout.getvalue()

        # Verify error messages appeared for invalid inputs
        self.assertIn("Invalid input. Please enter a valid number.", output)
        self.assertIn("Invalid input. Please enter a positive number.", output)
        self.assertIn("🎉 Time is up!", output)

    # 3. Test restarting the countdown when user enters 'y'
    @patch("time.sleep")
    @patch("builtins.input", side_effect=["1", "y", "2", "n"])
    @patch("sys.stdout", new_callable=StringIO)
    def test_restart_countdown(self, mock_stdout, mock_input, mock_sleep):
        timer.main()
        output = mock_stdout.getvalue()

        # Verify "Time is up!" appeared twice (once for each round)
        self.assertEqual(output.count("🎉 Time is up!"), 2)
        self.assertEqual(mock_sleep.call_count, 3)  # 1 second + 2 seconds


if __name__ == "__main__":
    unittest.main()
