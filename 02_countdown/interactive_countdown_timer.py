# =============================================================================
# Project     : Interactive Countdown Timer
# File        : interactive_countdown_timer.py
# Description : Counts down from a number entered by the user and offers to restart.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

while True:

    number = int(input("Enter your number to count down: "))

    while number >= 0:

        print(f"Countdown: {number}")

        if number == 0:
            print("🎉 Time is up!")

        number -= 1

    user_choice = input(
        "\nDo you want another countdown? (y/n): "
    ).lower().strip()

    if user_choice == "n":
        print("\nThanks for using the Countdown Timer!")
        break