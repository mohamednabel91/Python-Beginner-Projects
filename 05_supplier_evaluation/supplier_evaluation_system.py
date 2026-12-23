# =============================================================================
# Project     : Supplier Evaluation System
# File        : supplier_evaluation_system.py
# Description : Scores suppliers on quality, delivery, and price and reports their approval and risk status.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Score suppliers by quality, delivery, and price and report approval and risk."""


def header():
    print("=" * 40)
    print("📋 Supplier Evaluation System")
    print("=" * 40)


def calc_average(quality, delivery, price):
    return (quality * 0.4) + (delivery * 0.3) + (price * 0.3)


def get_supp_status(score):
    if score >= 90:
        return "Approved"
    elif score >= 80:
        return "Conditional"
    else:
        return "Rejected"


def get_supp_risk(score):
    if score >= 90:
        return "Low Risk"
    elif score >= 80:
        return "Medium Risk"
    else:
        return "High Risk"


def ask_score(prompt):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a valid number.")
            continue

        if not 0 <= value <= 100:
            print("Score must be between 0 and 100.")
            continue
        return value


def generate_report(quality, delivery, price):
    # Calculating the average based on the inputs
    avg_score = calc_average(quality, delivery, price)
    status = get_supp_status(avg_score)
    risk = get_supp_risk(avg_score)

    # Print the coordination report
    print("\n")
    header()
    print(f"Quality Score   : {quality:.2f}")
    print(f"Delivery Score  : {delivery:.2f}")
    print(f"Price Score     : {price:.2f}")
    print("*" * 50)
    print(f"Average Score   : {avg_score:.2f}")
    print("*" * 50)
    print(f"Status          : {status}")
    print(f"Risk Level      : {risk}")
    print("=" * 50)


# ==========================================
# Main Program
# ==========================================


def main():
    header()

    while True:  # While here to make loop if we need to add other supplier or not .. very helpful for checking more then 1 supplier
        # 1. Data Entry
        quality = ask_score("Please Enter Quality Score (0-100) = ")
        delivery = ask_score("Please Enter Delivery Rate Score (0-100) = ")
        price = ask_score("Please Enter Price Rate Score (0-100) = ")

        # 2. Print Report
        generate_report(quality, delivery, price)

        # 3. Question if need to check other supplier ?
        start_again = (
            input("\nEvaluate another supplier? (y/n): ").lower().strip()
        )  # used lower to be sure it's correct for condition

        # 4. condition for exit
        if start_again != "y":
            print("👋 Thanks for using Supplier Evaluation System!")
            break  # y for continue or n break the loop and exit.


if __name__ == "__main__":
    main()
