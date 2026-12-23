# =============================================================================
# Project     : Interactive Countdown Timer
# File        : interactive_countdown_timer.py
# Description : Counts down from a number entered by the user and offers to restart.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Count down from a number entered by the user and offer to restart."""

import time


def main():
    while True:
        # Get and validate user input
        try:
            number = int(input("Enter your number to count down: "))
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            continue

        if number <= 0:
            print("Invalid input. Please enter a positive number.")
            continue

        # Run the countdown
        while number > 0:
            print(f"Countdown: {number}")
            time.sleep(1)  # Wait 1 second between each count
            number -= 1

        # Print message after the loop finishes
        print("🎉 Time is up!")

        # Ask the user to restart
        user_choice = input("\nDo you want another countdown? (y/n): ").lower().strip()

        if user_choice != "y":
            print("\nThanks for using the Countdown Timer!")
            break


if __name__ == "__main__":
    main()
