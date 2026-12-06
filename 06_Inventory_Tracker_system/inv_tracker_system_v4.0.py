# =============================================================================
# Project     : Inventory Tracker System
# File        : inv_tracker_system_v4.0.py
# Description : Excel-based inventory tracker class to manage stock, audit logs, and export reorder reports.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""
==================================================
Project 6: Inventory Tracker System (v4.0 - Excel Edition)
Author: Mohamed Nabel (@mohamednabel91)
Description: Object-Oriented procurement & warehouse control system featuring:
             - Full Excel (.xlsx) Database Persistence using openpyxl
             - Multi-sheet Architecture (Inventory & Transactions Bin Card)
             - Automated Reorder Report Export to Styled Excel (.xlsx)
             - Capacity Management & Financial Valuation (KWD)
==================================================
"""

import os
from datetime import datetime

import openpyxl  # type: ignore[import-not-found]
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side  # type: ignore[import-not-found]


class InventoryTracker:
    """Manages warehouse inventory, stock movements, and reports using Excel."""

    def __init__(self, filename="inventory_master.xlsx"):
        self.filename = filename
        self.unsaved_changes = False  # True when the last save to Excel failed
        self.data = self.load_invtracker()

    # --- Styling Helper ---
    def _style_worksheet(self, ws, headers, header_color="1F4E78"):
        """Applies clean formatting, column widths, and header styling to a worksheet."""
        header_fill = PatternFill(
            start_color=header_color, end_color=header_color, fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF", size=11)
        thin_border = Border(
            left=Side(style="thin", color="D9D9D9"),
            right=Side(style="thin", color="D9D9D9"),
            top=Side(style="thin", color="D9D9D9"),
            bottom=Side(style="thin", color="D9D9D9"),
        )

        ws.append(headers)
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

        ws.row_dimensions[1].height = 24
        ws.freeze_panes = "A2"

    def _auto_fit_columns(self, ws):
        """Adjusts column widths automatically based on cell content."""
        for col in ws.columns:
            max_length = 0
            col_letter = col[0].column_letter
            for cell in col:
                val = str(cell.value or "")
                max_length = max(max_length, len(val))
            ws.column_dimensions[col_letter].width = max_length + 5

    # --- Excel Persistence Methods ---
    def load_invtracker(self):
        """Loads inventory and transaction history from the master Excel file."""
        if not os.path.exists(self.filename):
            data = {"inventory": {}, "transactions": []}
            self.data = data
            self.save_invtracker()
            return data

        wb = openpyxl.load_workbook(self.filename)
        inventory = {}
        transactions = []

        def safe_int(value, default=0):
            if isinstance(value, (bool, int, float, str)):
                try:
                    return int(value)
                except (TypeError, ValueError):
                    pass
            return default

        def safe_float(value, default=0.0):
            if isinstance(value, (bool, int, float, str)):
                try:
                    return float(value)
                except (TypeError, ValueError):
                    pass
            return default

        # Load Inventory sheet
        if "Inventory" in wb.sheetnames:
            ws_inv = wb["Inventory"]
            for row in ws_inv.iter_rows(min_row=2, values_only=True):
                if row[0]:  # Ensure Material Code exists
                    code = str(row[0]).strip().upper()
                    inventory[code] = {
                        "name": str(row[1]),
                        "category": str(row[2]),
                        "stock": safe_int(row[3]),
                        "max_capacity": safe_int(row[4]),
                        "reorder_point": safe_int(row[5]),
                        "unit_price": safe_float(row[6]),
                    }

        # Load Transactions sheet
        if "Transactions" in wb.sheetnames:
            ws_tx = wb["Transactions"]
            for row in ws_tx.iter_rows(min_row=2, values_only=True):
                if row[0]:
                    transactions.append(
                        {
                            "date": str(row[0]),
                            "type": str(row[1]),
                            "code": str(row[2]),
                            "qty": safe_int(row[3]),
                            "new_stock": safe_int(row[4]),
                        }
                    )

        return {"inventory": inventory, "transactions": transactions}

    def save_invtracker(self):
        """Saves current inventory and transactions into a formatted Excel workbook."""
        wb = openpyxl.Workbook()

        # 1. Setup Inventory Sheet
        ws_inv = wb.active
        if ws_inv is None:
            ws_inv = wb.create_sheet()
        ws_inv.title = "Inventory"
        inv_headers = [
            "Material Code",
            "Material Name",
            "Category",
            "Current Stock",
            "Max Capacity",
            "Reorder Point",
            "Unit Price (KWD)",
            "Total Value (KWD)",
        ]
        self._style_worksheet(ws_inv, inv_headers, header_color="1F4E78")

        alert_fill = PatternFill(
            start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"
        )

        for code, info in self.data["inventory"].items():
            total_val = round(info["stock"] * info["unit_price"], 3)
            row_data = [
                code,
                info["name"],
                info["category"],
                info["stock"],
                info["max_capacity"],
                info["reorder_point"],
                info["unit_price"],
                total_val,
            ]
            ws_inv.append(row_data)

            # Format currency cells and highlight low-stock items
            current_row = ws_inv.max_row
            ws_inv.cell(row=current_row, column=7).number_format = "0.000"
            ws_inv.cell(row=current_row, column=8).number_format = "0.000"

            if info["stock"] <= info["reorder_point"]:
                for col_idx in range(1, len(inv_headers) + 1):
                    ws_inv.cell(row=current_row, column=col_idx).fill = alert_fill

        self._auto_fit_columns(ws_inv)

        # 2. Setup Transactions Sheet
        ws_tx = wb.create_sheet(title="Transactions")
        tx_headers = ["Date & Time", "Type", "Material Code", "Quantity", "New Balance"]
        self._style_worksheet(ws_tx, tx_headers, header_color="2F5597")

        for tx in self.data["transactions"]:
            ws_tx.append(
                [
                    tx["date"],
                    tx["type"],
                    tx["code"],
                    tx["qty"],
                    tx["new_stock"],
                ]
            )

        self._auto_fit_columns(ws_tx)

        # Save file with protection against open Excel file lock
        # Returns True if the file was written, False if it is locked by Excel
        try:
            wb.save(self.filename)
        except PermissionError:
            print(
                f"❌ ERROR: Please close '{self.filename}' in Excel first so changes can be saved!"
            )
            self.unsaved_changes = True
            return False

        self.unsaved_changes = False
        return True

    def _report_save(self, success_message):
        """Saves to Excel, then prints the success message only if the save worked."""
        if self.save_invtracker():
            print(success_message)
        else:
            print(
                "⚠️ Change recorded in memory but NOT saved yet. "
                "It will be saved with your next action or when you exit."
            )

    # --- Core Inventory Operations ---
    def add_material(self):
        material_code = input("Please Enter Material Code: ").strip().upper()
        if not material_code:
            print("❌ Material code cannot be empty!")
            return

        if material_code in self.data["inventory"]:
            print(f"⚠️ Material '{material_code}' already exists!")
            return

        while True:
            name = input("Material Name: ").strip().title()
            if name:
                break
            print("⚠️ Name cannot be empty!")

        while True:
            category = input("Category Name (e.g., PPE, Tools): ").strip().upper()
            if category:
                break
            print("⚠️ Category cannot be empty!")

        while True:
            try:
                stock = int(input("Please enter Current Stock: "))
                if stock >= 0:
                    break
                print("⚠️ Stock can't be less than 0!")
            except ValueError:
                print("⚠️ Invalid number! Enter a valid integer.")

        while True:
            try:
                max_capacity = int(input("Max Capacity for this item: "))
                if max_capacity > 0 and max_capacity >= stock:
                    break
                print(
                    f"⚠️ Max Capacity must be > 0 and at least equal to Current Stock ({stock})!"
                )
            except ValueError:
                print("⚠️ Invalid Capacity! Enter a valid integer.")

        while True:
            try:
                reorder_point = int(input("Enter Reorder Point: "))
                if 0 <= reorder_point <= max_capacity:
                    break
                print(
                    f"⚠️ Reorder Point must be between 0 and Max Capacity ({max_capacity})!"
                )
            except ValueError:
                print("⚠️ Invalid Reorder Point! Enter a valid integer.")

        while True:
            try:
                unit_price = float(input("Unit Price (KWD): "))
                if unit_price > 0:
                    break
                print("⚠️ Price must be greater than 0!")
            except ValueError:
                print("⚠️ Invalid price! Enter a valid number.")

        self.data["inventory"][material_code] = {
            "name": name,
            "category": category,
            "stock": stock,
            "max_capacity": max_capacity,
            "reorder_point": reorder_point,
            "unit_price": unit_price,
        }

        if stock > 0:
            self.data["transactions"].append(
                {
                    "type": "OPENING",
                    "code": material_code,
                    "qty": stock,
                    "new_stock": stock,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
            )

        self._report_save(f"✅ '{material_code}' added and saved to '{self.filename}'!")

    def receive_stock(self):
        material_code = input("Enter Material Code: ").strip().upper()
        if material_code not in self.data["inventory"]:
            print(f"⚠️ '{material_code}' not found in inventory!")
            return

        current_stock = self.data["inventory"][material_code]["stock"]
        max_capacity = self.data["inventory"][material_code]["max_capacity"]
        available_space = max_capacity - current_stock

        while True:
            try:
                qty = int(input("Please enter Received Quantity: "))
                if qty <= 0:
                    print("⚠️ Quantity must be greater than 0!")
                    continue
                if (current_stock + qty) > max_capacity:
                    print(
                        f"⚠️ Exceeds max capacity ({max_capacity})! Available space: {available_space} pcs."
                    )
                    continue
                break
            except ValueError:
                print("⚠️ Invalid Quantity! Enter a valid integer.")

        self.data["inventory"][material_code]["stock"] += qty
        new_stock = self.data["inventory"][material_code]["stock"]

        self.data["transactions"].append(
            {
                "type": "IN",
                "code": material_code,
                "qty": qty,
                "new_stock": new_stock,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
        )

        self._report_save(
            f"✅ '{qty}' pcs added successfully! New balance: {new_stock}"
        )

    def issue_stock(self):
        material_code = input("Enter Material Code: ").strip().upper()
        if material_code not in self.data["inventory"]:
            print(f"⚠️ '{material_code}' not found in inventory!")
            return

        current_stock = self.data["inventory"][material_code]["stock"]
        if current_stock == 0:
            print(f"⚠️ '{material_code}' is out of stock!")
            return

        while True:
            try:
                qty_issue = int(
                    input(f"Enter Quantity to issue (Available: {current_stock}): ")
                )
                if qty_issue <= 0:
                    print("⚠️ Quantity must be greater than 0!")
                    continue
                if qty_issue > current_stock:
                    print(f"⚠️ Insufficient stock! Only {current_stock} pcs available.")
                    continue
                break
            except ValueError:
                print("⚠️ Invalid Quantity! Enter a valid integer.")

        self.data["inventory"][material_code]["stock"] -= qty_issue
        new_stock = self.data["inventory"][material_code]["stock"]

        self.data["transactions"].append(
            {
                "type": "OUT",
                "code": material_code,
                "qty": qty_issue,
                "new_stock": new_stock,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
        )

        self._report_save(
            f"✅ '{qty_issue}' pcs of '{material_code}' issued successfully! Remaining: {new_stock}"
        )

        reorder_point = self.data["inventory"][material_code]["reorder_point"]
        if new_stock <= reorder_point:
            print(
                f"🚨 LOW STOCK ALERT: '{material_code}' reached reorder point ({new_stock} <= {reorder_point})!"
            )

    # --- Reporting & Excel Export Methods ---
    def reorder_report(self):
        if not self.data["inventory"]:
            print("📭 Inventory is empty!")
            return

        print("\n🚨 REORDER ALERT REPORT")
        print("=" * 65)
        reorder_items = []

        for code, info in self.data["inventory"].items():
            if info["stock"] <= info["reorder_point"]:
                suggested_qty = info["max_capacity"] - info["stock"]
                est_cost = round(suggested_qty * info["unit_price"], 3)
                print(
                    f"⚠️ [{code}] {info['name']} | Stock: {info['stock']} "
                    f"(ROP: {info['reorder_point']}) | Suggested Order: {suggested_qty} pcs"
                )
                reorder_items.append((code, info, suggested_qty, est_cost))

        if not reorder_items:
            print("✅ All items are above reorder point!")
            print("=" * 65)
            return

        print("=" * 65)
        export_choice = (
            input("Export this Reorder Report to Excel (.xlsx)? (y/n): ")
            .strip()
            .lower()
        )
        if export_choice == "y":
            self.export_reorder_excel(reorder_items)

    def export_reorder_excel(self, reorder_items):
        """Exports low-stock items to a dated, management-ready Excel report."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        report_filename = f"reorder_report_{today_str}.xlsx"

        wb = openpyxl.Workbook()
        ws = wb.active
        if ws is None:
            ws = wb.create_sheet()
        ws.title = "Reorder Report"

        headers = [
            "Material Code",
            "Material Name",
            "Category",
            "Current Stock",
            "Reorder Point",
            "Max Capacity",
            "Suggested Order Qty",
            "Unit Price (KWD)",
            "Estimated Cost (KWD)",
        ]
        self._style_worksheet(ws, headers, header_color="C00000")

        total_est_cost = 0
        for code, info, suggested_qty, est_cost in reorder_items:
            total_est_cost += est_cost
            ws.append(
                [
                    code,
                    info["name"],
                    info["category"],
                    info["stock"],
                    info["reorder_point"],
                    info["max_capacity"],
                    suggested_qty,
                    info["unit_price"],
                    est_cost,
                ]
            )
            row_idx = ws.max_row
            ws.cell(row=row_idx, column=8).number_format = "0.000"
            ws.cell(row=row_idx, column=9).number_format = "0.000"

        # Add Total Row at the bottom
        ws.append(
            [
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "TOTAL ESTIMATED COST:",
                round(total_est_cost, 3),
            ]
        )
        total_row = ws.max_row
        ws.cell(row=total_row, column=8).font = Font(bold=True)
        ws.cell(row=total_row, column=9).font = Font(bold=True)
        ws.cell(row=total_row, column=9).number_format = "0.000"

        self._auto_fit_columns(ws)

        try:
            wb.save(report_filename)
            print(f"📊 Reorder report exported successfully to '{report_filename}'!")
        except PermissionError:
            print(f"❌ ERROR: Please close '{report_filename}' in Excel and try again!")

    def view_inventory(self):
        if not self.data["inventory"]:
            print("📭 Inventory is empty!")
            return

        print("\n📦 CURRENT INVENTORY & VALUATION REPORT")
        print("=" * 75)
        total_value = 0

        for code, info in self.data["inventory"].items():
            item_value = info["stock"] * info["unit_price"]
            total_value += item_value
            if info["max_capacity"] > 0:
                occupancy = (info["stock"] / info["max_capacity"]) * 100
            else:
                occupancy = 0.0
            print(
                f"🔹 [{code}] {info['name']} ({info['category']}) | "
                f"Stock: {info['stock']}/{info['max_capacity']} ({occupancy:.1f}%) | "
                f"Value: {item_value:.3f} KWD"
            )

        print("=" * 75)
        print(f"💰 TOTAL WAREHOUSE VALUATION: {total_value:.3f} KWD")
        print("=" * 75)

    def view_transactions(self):
        if not self.data["transactions"]:
            print("📭 No transactions recorded yet!")
            return

        print("\n📜 WAREHOUSE TRANSACTION HISTORY (BIN CARD)")
        print("=" * 70)
        for tx in self.data["transactions"]:
            print(
                f"🕒 {tx['date']} | [{tx['type']:<7}] | "
                f"Code: {tx['code']} | Qty: {tx['qty']} | Balance: {tx['new_stock']}"
            )
        print("=" * 70)

    # --- CLI Interface ---
    def show_menu(self):
        print("\n" + "=" * 50)
        print("   📦 INVENTORY TRACKER SYSTEM (v4.0 - Excel)")
        print("=" * 50)
        print("1. Add New Material")
        print("2. Receive Stock (IN)")
        print("3. Issue Stock (OUT)")
        print("4. View Inventory & Valuation Report")
        print("5. View & Export Reorder Alert Report")
        print("6. View Transaction History")
        print("7. Exit")
        print("=" * 50)

    def exit_safely(self):
        """Retries any failed save before exiting. Returns True if the program may exit."""
        while self.unsaved_changes:
            print(f"⚠️ You have changes that were not saved to '{self.filename}'.")
            answer = input(
                "Close the file in Excel, then press Enter to retry (or type 'q' to quit WITHOUT saving): "
            )
            if answer.strip().lower() == "q":
                confirm = (
                    input("Are you sure? Unsaved changes will be LOST (y/n): ")
                    .strip()
                    .lower()
                )
                if confirm == "y":
                    print("👋 Goodbye! (unsaved changes were discarded)")
                    return True
                continue
            self.save_invtracker()

        print(f"👋 Goodbye! All data is saved safely in '{self.filename}'.")
        return True

    def main(self):
        while True:
            self.show_menu()
            choice = input("Choose (1-7): ").strip()
            if choice == "1":
                self.add_material()
            elif choice == "2":
                self.receive_stock()
            elif choice == "3":
                self.issue_stock()
            elif choice == "4":
                self.view_inventory()
            elif choice == "5":
                self.reorder_report()
            elif choice == "6":
                self.view_transactions()
            elif choice == "7":
                if self.exit_safely():
                    break
            else:
                print("❌ Invalid choice! Please enter a number from 1 to 7.")


if __name__ == "__main__":
    tracker = InventoryTracker()
    tracker.main()
