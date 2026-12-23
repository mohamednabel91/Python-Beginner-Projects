# Python Beginner Projects 🐍

[![tests](https://github.com/mohamednabel91/Python-Beginner-Projects/actions/workflows/tests.yml/badge.svg)](https://github.com/mohamednabel91/Python-Beginner-Projects/actions/workflows/tests.yml)

**Repository release v1.1.0**

I built this collection of beginner Python projects and debugging exercises to practice Python fundamentals, problem-solving, and clean code.

I use supply chain and procurement scenarios to practice working with data, writing modular functions, and reviewing code.

---

## 🛠️ Projects & Exercises

### 0. Debugging & Code Review Exercises

A dedicated series of debugging challenges focused on inspecting buggy code, identifying logic errors, analyzing scope behaviors, and refactoring for production-ready efficiency

* Set 1 (debugging_exercises_01.py & debugging_exercises_02.py): Practical debugging challenges covering loop counters, infinite loop prevention, `while-else` control flows, `if-elif` conditional hierarchy order, scope initialization (`NameError`), arithmetic operator precedence, and missing `return` statements (`TypeError`)
* Set 2 (debugging_exercises_03.py): 5 advanced functional challenges inspired by procurement & inventory logic, covering boundary conditions (`<=` vs `<`), pure functions vs scope modification, strict boolean evaluation (`and` vs `or`), default parameter ordering (`SyntaxError`), and defensive checks against division by zero (`ZeroDivisionError`)
* Set 3 (debugging_exercises_04.py): Practical debugging & refactoring challenges covering logical operator selection (`and` vs `or`), variable scope/naming typos (`NameError`), defensive validation against `ZeroDivisionError`, and standard return-value modular structures
* Set 4 (debugging_exercises_05.py): Intermediate debugging challenges reinforcing conditional logic, loop control, data structure manipulation, and clean function return patterns
* Set 5 (dictionaries_supply_chain_training.py): Practical dictionary exercises covering CRUD operations, nested dictionaries, data filtering, aggregation logic, inventory management, fleet tracking, supplier evaluation, and procurement-focused business scenarios
* Set 6 (debugging_Supply Chain & Procurement Practice.py): A collection of 10 practical debugging exercises focused on identifying and fixing syntax, runtime (`KeyError`, `ValueError`, `AttributeError`), and logical bugs in supply chain and procurement scripts
* Set 7 (dictionary_business_scenarios.py): Focused on business logic, RFQ evaluation, inventory management, fleet tracking, and supplier assessment using Python
* Set 8 (debugging_exercises_06_pos_and_inventory.py): 12 real-world debugging challenges focused on POS billing math, dictionary lookups, stock guards, exception handling, and JSON data initialization
* Set 9 (debugging_exercises_07.py): 10 practical business logic scenarios covering tiered discount thresholds, inventory stock updates, cart accumulation, string normalization, zero-division guards, safe dictionary `.get()` lookups, list comprehension filtering, tax precedence, mutable default argument fixes, and Kuwaiti phone validation
* Set 10 (debugging_exercises_08.py): 8 Object-Oriented Programming (OOP) debugging challenges covering `self` binding (`TypeError`), instance vs. local attribute initialization (`AttributeError`), internal sibling method calls, `__repr__` object formatting, `return` vs. `print` in methods, shared mutable class dictionary traps, encapsulation price-validation guards, and custom `to_dict()` JSON serialization

### 1. Interactive Multiplication Table Generator

(multiplication-table-python.py & multiplication_table_v2.py) - v2.0

An interactive multiplication trainer refactored from a basic loop script into a modular, dual-mode CLI application:

* **Learn Mode (`generate_table`):** Generates clean multiplication tables for any number with customizable upper limits (e.g., 1 to 10 or 1 to 12)
* **Interactive Quiz Mode (`start_quiz`):** Tests the user with randomized multiplication questions (`random.randint`), tracks the final score, and lists mistakes for review
* **Modular Architecture:** Refactored into single-responsibility functions (`get_valid_int`, `generate_table`, `start_quiz`, `main_lines`, `main`) with a `while True` menu loop
* **Defensive Input Validation:** Protects all numeric prompts against invalid text inputs using `try...except ValueError` handling

### 2. Interactive Countdown Timer

A simple countdown timer that:

* Takes a positive integer from the user and rejects text, zero, and negative input
* Counts down to zero, waiting one second between counts
* Displays a completion message
* Allows the user to start another countdown
* Exits when requested

Covered by `test_countdown.py`.

### 3. Number Guessing Game

A simple guessing game that:

* Generates a random number between 1 and 100
* Gives hints when the guess is too high or too low
* Tracks the number of attempts and limits the player to 10
* Allows the player to restart the game
* Displays a Game Over message when attempts run out
* Uses `ask_guess`, `check_guess`, and `main`; invalid input does not use an attempt. Covered by `test_number_guessing.py`

### 4. Simple & Continuous Calculator

(simple_continuous_calculator.py, simple_continuous_calculator_v2.0.py, & simple_continuous_calculator_v3.0.py) - v3.0 (OOP)

A CLI calculator showcasing progressive software architecture across three iterations:

* **v1.0 (Procedural):** Core arithmetic functions with continuous calculation loops and basic zero-division checks
* **v2.0 (Modular & Dictionary Dispatch):** Refactored with `OPERATIONS` dictionary mapping, session calculation history (`show_history`), and defensive input validation (`get_valid_float`, `get_valid_operation`)
* **v3.0 (Object-Oriented):** Encapsulates state (`self.history`, `self.operations`) and all calculation logic inside a clean, reusable `Calculator` class

### 5. Supplier Evaluation System 📦

A practical procurement-focused application that:

* Calculates a weighted supplier performance score (Quality: 40%, Delivery: 30%, Price: 30%)
* Automatically assigns Supplier Status (*Approved*, *Conditional*, *Rejected*)
* Assesses Supplier Risk Level (*Low Risk*, *Medium Risk*, *High Risk*)
* Features modular Python functions for clean code architecture
* Formats output into a clean, professional summary report
* Implements continuous evaluation loops to evaluate multiple suppliers
* Uses `ask_score` to re-prompt for text, scores outside 0–100, and NaN; covered by `test_supplier_evaluation.py`

### 6. Inventory Tracker System 📦

(`inv_tracker_system.py`) - v4.1 (Excel Edition)

A warehouse and procurement inventory tracker that started as a single-item session script and grew, version by version, into a multi-SKU system that stores its data in Excel. The repo keeps only the latest version; earlier versions are in the Git history.

* **Multi-SKU Inventory:** Manages any number of materials by unique `material_code`, with item name, category, current stock, `max_capacity`, `reorder_point`, and `unit_price` (KWD).
* **Stock Movements & Capacity Limits:** Records `OPENING`, `IN` (Receive), and `OUT` (Issue) movements and rejects negative quantities, issues larger than the available stock, and receipts above the maximum capacity.
* **Reorder Alert Report:** `reorder_report` lists every item at or below its `reorder_point` and can export the list to a formatted Excel file.
* **Valuation & Occupancy:** `view_inventory` shows the value of each item, its occupancy rate (`%`), and the total warehouse value in KWD (`:.3f`).
* **Bin Card (Audit Trail):** Every movement is logged with a `YYYY-MM-DD HH:MM` timestamp, type, quantity, and running balance (`view_transactions`).
* **Excel Storage:** Uses `openpyxl` (listed in `requirements.txt`) to keep inventory and transactions in separate sheets of one workbook.
* **Safe Saving:** Text fields are stored as text, saves go through a temporary file with a backup, and changes made to the file in Excel while the program is open are detected before saving.

#### Safer Exit & Data Checks (v4.1)

* **Save a copy on exit:** If the file was changed in Excel and you choose not to overwrite it, you can type `c` at exit to save your work to a new timestamped file instead of losing it.
* **Bin Card checks on load:** Each transaction row must have a valid date, a material code that exists in the Inventory sheet, and a New Balance that matches the movement. The last balance of each item must also match its Current Stock. Dates retyped in Excel are accepted.
* **Unique report names:** Reorder reports and saved copies include the time (`HHMMSS`), so a second export on the same day no longer replaces the first.

> Workbooks with inconsistent data that loaded in v4.0 may now be refused. The program lists the rows to fix.

#### Version History

* **v4.1:** Save-a-copy option at exit, Bin Card validation (dates, codes, balances, stock), and time-stamped report names.
* **v4.0:** Moved storage from JSON to Excel, added the Excel reorder report, safe saving with a backup, and detection of outside changes.
* **v3.0:** Rebuilt as an `InventoryTracker` class that holds the data, file handling, stock movements, and reports.
* **v2.0:** Multi-SKU inventory with JSON persistence (`inv_tracker.json`), the Bin Card, reorder alerts, and KWD valuation.
* **v1.4:** Single-item stock tracker for one session.

### 7. Supplier List Manager 📦

(supplier_list_manager.py) / (supplier_list_manager_v2.py) - v2.0 / (supplier_list_manager_v3.py) (v3.0)

An interactive CLI procurement tool upgraded to a dictionary-based architecture to maintain and manage an active directory of approved suppliers:

* **Login Practice (v2.0 and v3.0):** Includes a simple login (`login()`) with demo credentials for practice. The program denies access after three failed attempts.
* **Dictionary-Based CRUD Management:** Stores supplier records with nested attributes (`category` and `status`), supporting adding, viewing, updating status, and deleting suppliers. v2.0 keeps records in memory only.
* **JSON Data Persistence (v3.0):** Loads suppliers from `suppliers.json` at startup (`load_suppliers`) and saves after every add, update, or delete (`save_suppliers`). If the file is damaged, the program stops with a message and leaves the file unchanged. Covered by `test_supplier_list_manager.py`.
* **Partial-Match Smart Search:** Allows searching suppliers using partial keywords rather than exact full-name matches.
* **Duplicate Prevention & Validation:** Protects against duplicate entries and empty inputs with defensive exception handling (`try...except ValueError`).
* **Supplier Statistics (v3.0):** Displays the total number of suppliers in the list summary using `count_suppliers`.
* **Modular Architecture:** Refactored into single-responsibility functions (`main`, `show_menu`, `get_choice`, `add_supplier`, `view_suppliers`, `search_supplier`, `update_supplier`, `delete_supplier`) with docstrings and `enumerate` formatting.

### 8. Vendor Evaluation Matrix 📊

(vendor_evaluation_matrix_v2.py & vendor_evaluation_matrix_v3.py) - v3.0

A modular procurement decision-support CLI application designed to evaluate and rank competing vendors using a two-stage technical and commercial scoring methodology with persistent storage:

* **Technical Qualification Gate:** Classifies vendors as *Passed* or *Rejected* using the mandatory technical threshold (`score >= 70` to pass), excluding rejected vendors from commercial ranking.
* **Weighted Commercial Scoring:** Calculates overall commercial performance dynamically using procurement weights (**Price: 40%**, **Quality: 35%**, **Delivery: 25%**).
* **Winner Selection Engine (`find_best_vendor`):** Iterates through qualified vendors and returns a tuple `(best_score, best_vendor)` to generate a formatted Best Vendor Award Report.
* **Zero-Score Selection (`v3.0`):** Selects a qualified vendor even when the weighted score is zero; covered by `test_vendor_matrix.py`.
* **JSON Data Persistence (`v3.0`):** Automatically saves and loads vendor evaluation records using a local `vendors.json` file (`json.load` / `json.dump`) so data persists across sessions.
* **Defensive Input & Edge-Case Protection:** Enforces strict `0–100` score boundaries, prevents duplicate vendor entries, handles `ValueError` and `FileNotFoundError` exceptions, and safely manages empty or unqualified vendor lists.

---

## What's New in v1.1.0

This release adds saved data to Supplier List Manager v3.0.

* Supplier records are saved to `suppliers.json` and loaded the next time the program starts.
* The program now starts with an empty supplier list instead of two sample suppliers.
* New automated tests cover saving, loading, and missing or damaged files.
* The generated `suppliers.json` file is excluded by `.gitignore`.

---

## What's New in v1.0.2

This release updates the sample data and login roadmap wording.

* Five debugging exercise files use consistent generic supplier names and a generic item name (Blade Fuse).
* The login roadmap entry describes the exercise as practice with demo credentials.

---

## What's New in v1.0.1

This release improves the documentation and practice data across the collection.

* Supplier List Manager v2.0 and v3.0 use invented supplier names and a demo login username for practice. The file descriptions now accurately describe the login and total supplier count.
* The generated `vendors.json` file is excluded by `.gitignore`.
* The README clarifies the calculator versions, supplier statistics, login exercise, and how vendor records are saved.

---

## What's New in v1.0.0

This release brings the project documentation up to date and makes the collection easier to use.

* All 18 Python files outside the debugging exercises follow the standard file header and module docstring format.
* Installation and usage instructions cover virtual environment setup, dependencies, project execution, and development checks. The Tech Stack section lists the tools used.
* Supplier List Manager now documents its supplier count and in-memory storage. The roadmap reflects JSON persistence in Vendor Evaluation Matrix.
* Repeated feature and concept descriptions have been consolidated, and Markdown formatting has been corrected.

---

## 🧠 Concepts Practiced

Through these projects, I practiced:

* Variables & Primitive Data Types.
* Python Lists & Dynamic Sequences (`append()`, `remove()`, `len()`, `zip()`, `enumerate()`)
* Python Dictionaries, Nested Dictionary Structures & CRUD Operations
* User Input Handling, String Sanitization & ID Padding (`strip()`, `lower()`, `title()`, `zfill()`)
* Print Formatting, Decimal Precision Formatting (`:.3f`, `:.2f`), & F-strings
* Modular Code Architecture with Pure Functions & `return` Statements
* Weighted Average & Mathematical Calculation Logic
* Dynamic KPI Calculations (Warehouse Occupancy Rate %, Valuation Reports)
* Random Number Generation (`random.randint`)
* Control Flow (`if` / `elif` / `else`) & Logical Operators (`and`, `or`, `not`)
* Iteration Controls (`while` Loops, `for` Loops, `break`, `continue`)
* Defensive Programming & Exception Handling (`try...except ValueError`), Stock Boundary Validation, Duplicate Prevention & Zero-Division Risk Prevention
* Business Rule Implementation, Technical Qualification & Decision-Making Algorithms
* File Handling & JSON Data Persistence (`with open()`, `json.load()`, `json.dump()`, `FileNotFoundError` handling)
* Audit Trails, String Accumulation (`+=`) & Timestamp Formatting (`datetime.now().strftime()`)
* Object-Oriented Programming (OOP) Fundamentals (`class`, `__init__`, `self`, instance vs. class attributes, `__repr__`, encapsulation guards, `to_dict()` JSON serialization) & Dictionary Dispatch Patterns

---

## Installation / Usage

### Requirements

* Python 3.10 or newer
* `openpyxl` (3.1 or newer), the only runtime dependency, used by Inventory Tracker to work with Excel files
* `requirements-dev.txt` for the optional development tools (pytest and Ruff), including the runtime dependency

Open PowerShell in the repository root. Create a virtual environment, install the runtime dependency, and run the multiplication table project. Exit the project before continuing with the development tools and tests.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\01_multiplication\multiplication_table_v2.py

.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pytest -q
```

Each numbered project folder contains scripts that can be run individually. Run Vendor Evaluation Matrix v3.0 from its project folder because it loads and saves `vendors.json` in the current working directory. On the first run, the program starts with an empty vendor list if the file does not exist and creates the file when it first saves vendor records. This generated file is not committed to the repository.

Supplier List Manager v3.0 can be run from any folder because it keeps `suppliers.json` next to the script. It starts with an empty supplier list and creates the file when you add the first supplier. This file is not committed either.

---

## Tech Stack

| Technology | Purpose |
| --- | --- |
| Python | Core language for CLI projects and debugging exercises |
| openpyxl | Excel storage and formatted inventory reports |
| pytest | Automated testing |
| Ruff | Linting and code formatting |

---

## 🎯 Purpose of This Repository

I am currently learning Python step by step. Instead of only studying theory, I am building small projects and analyzing code bugs to strengthen my understanding of programming logic, supply chain automation, and problem-solving skills.

---

### 📚 Learning Approach

This repository follows a project-based learning approach.

Each project starts with a simple version and is gradually improved through debugging, refactoring, code reviews, feature enhancements, and real-world business scenarios.

The objective is not only learning Python syntax but also developing problem-solving skills, software design thinking, and supply chain automation concepts.

---

### 🚀 Future Roadmap

* 🔐 Login Practice (demo credentials) ✅
* 📊 Vendor Evaluation Matrix with JSON Data Persistence ✅
* 📁 File-Based Supplier List Manager (JSON) ✅
* 🏗️ Object-Oriented Programming (OOP) ✅
* 📈 Procurement KPI Dashboard
* 🐼 Data Analysis with Pandas

---

### 📊 Repository Statistics

* 📊 8 Practical Python Projects.
* 📊 10 Debugging Exercise Sets.
* 📊 Supply Chain & Procurement-Focused Scenarios.
* 📊 Progressive Refactoring & Code Review Practice.
* 📊 Dictionary-Based, OOP & JSON-Persistent Business Applications.

---

## Version History

* **v1.1.0:** Added JSON storage and automated tests to Supplier List Manager v3.0.
* **v1.0.2:** Replaced sample company and brand names in debugging exercises with generic names and clarified the login roadmap.
* **v1.0.1:** Corrected Supplier List Manager documentation and practice data, excluded generated vendor data, and clarified the README.
* **v1.0.0:** Standardized Python file documentation and completed the README. All 18 automated tests pass.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Mohamed Nabel**  
*Procurement & Operations Professional | Python Automation*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/mohamed-nabel-abdeldayem-b80174a5)
[![GitHub](https://img.shields.io/badge/GitHub-mohamednabel91-181717?style=flat&logo=github)](https://github.com/mohamednabel91)
