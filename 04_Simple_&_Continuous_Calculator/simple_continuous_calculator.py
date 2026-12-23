# =============================================================================
# Project     : Simple & Continuous Calculator
# File        : simple_continuous_calculator.py
# Description : Runs an interactive calculator with basic arithmetic operations and division guards.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Run a continuous calculator with basic arithmetic and division guards."""

import sys

print("=" * 50)
print("🧮 Calculator Project")
print("=" * 50)


def add(num1, num2):
    return num1 + num2


def subtract(num1, num2):
    return num1 - num2


def multiply(num1, num2):
    return num1 * num2


def division(num1, num2):
    return num1 / num2


def modulo(num1, num2):
    return num1 % num2


def power(num1, num2):
    return num1**num2


while True:
    num1 = float(input("Enter first Number = "))

    while True:
        process = input("Choose operation (+ , - , * , / , % , **): ").strip()
        num2 = float(input("Enter next Number = "))

        if process == "+":
            total = add(num1, num2)
        elif process == "-":
            total = subtract(num1, num2)
        elif process == "*":
            total = multiply(num1, num2)
        elif process == "/":
            if num2 == 0:
                print("❌ Error: Division by zero is not allowed.")
                continue
            total = division(num1, num2)
        elif process == "%":
            if num2 == 0:
                print("❌ Error: Modulo by zero is not allowed.")
                continue
            total = modulo(num1, num2)
        elif process == "**":
            total = power(num1, num2)
        else:
            print("❌ Invalid operation! Please try again.")
            continue

        print(f"👉 Result: {num1} {process} {num2} = {total}")
        print("=" * 50)

        # The option to continue with the existing total
        choice = (
            input(
                f"Type 'y' to continue calculating with {total}, 'n' for new calculation, or 'q' to quit: "
            )
            .lower()
            .strip()
        )

        if choice == "y":
            num1 = total  # The old output as num1 for the next process
        elif choice == "n":
            print("=" * 50)
            break  # Exiting the inner loop to start with a new number
        else:
            print("👋 Thanks for using Calculator!")
            sys.exit()  # Terminate the entire program
