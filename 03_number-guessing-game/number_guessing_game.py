# =============================================================================
# Project     : Number Guessing Game
# File        : number_guessing_game.py
# Description : Runs a number guessing game with hints, an attempt limit, and a restart option.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Run a number guessing game with hints, an attempt limit, and a restart option."""

import random


def header():
    print("=" * 50)
    print("🎯 Number Guessing Game")
    print("Try to guess the secret number between 1 and 100!")
    print("=" * 50)


def ask_guess(prompt):
    while True:
        try:
            value = int(input(prompt))
            if 1 <= value <= 100:
                return value
            else:
                print("❌ Invalid input. Please enter a number between 1 and 100.")
        except ValueError:
            print("❌ Invalid input. Please enter a valid integer.")


def check_guess(guess, secret, attempts):
    if guess == secret:
        print("🎉 Congratulations! Correct answer.")
        print(f"You won after {attempts} attempts!")
        return True
    elif guess > secret:
        print("💡 The target number is smaller than that!")
    else:
        print("💡 The target number is greater than this!")
    return False


def main():
    header()

    while True:
        secret_number = random.randint(1, 100)
        attempts = 1
        max_attempts = 10

        while attempts <= max_attempts:
            print(f"\nAttempt {attempts}/{max_attempts}")
            guess = ask_guess("Guess number 🎯 = ")

            if check_guess(guess, secret_number, attempts):
                break

            attempts += 1
        else:
            print(f"\n💀 Game Over! The number was {secret_number}")

        play_again = input("\nPlay Again? (y/n): ").lower().strip()
        if play_again != "y":
            print("👋 Thanks for playing!")
            break


if __name__ == "__main__":
    main()
