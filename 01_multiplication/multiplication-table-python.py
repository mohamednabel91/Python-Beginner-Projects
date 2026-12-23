# =============================================================================
# Project     : Interactive Multiplication Table Generator
# File        : multiplication-table-python.py
# Description : Generates a multiplication table for a number entered by the user.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Generate a multiplication table for a number entered by the user."""

# First multiplication table
number = int(input("Enter a number: "))

for i in range(1, 11):
    result = i * number
    print(f"{i} x {number} = {result}")

print("-" * 30)

# Generate additional tables
while True:
    number = int(input("Enter a new number (0 to exit): "))

    # Exit condition
    if number == 0:
        print("\nThank you for using the Multiplication Table Generator!")
        break

    print(f"\nMultiplication Table for {number}")
    print("-" * 30)

    for i in range(1, 11):
        result = i * number
        print(f"{i} x {number} = {result}")

    print("-" * 30)
