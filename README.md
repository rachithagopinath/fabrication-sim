# FabMatrix: Semiconductor Wafer & Parametric Test Database System

A modular Python and SQLite3 application designed to model a semiconductor manufacturing and testing facility. It tracks wafer fabrication lots, process execution steps, and Wafer Acceptance Testing (WAT) parameters such as threshold voltage, leakage current, and die yield rates.

## Project Structure

The application is split into three modular Python files:

* `database.py`: Handles SQLite schema creation, foreign key enforcement, and database seeding with realistic semiconductor fabrication data.
* `analytics.py`: Connects to the database to run yield calculations, parametric averages, and traceability queries.
* `main.py`: The entry point script that orchestrates database initialization, seeding, and reporting.

## Features

* **Relational Schema:** Models the hierarchy between Wafers, Fab Process Logs, and Electrical Test Metrics using SQLite foreign key constraints.
* **Automated Data Seeding:** Populates the database with realistic fab parameters (e.g., 7nm node specifications, ASML lithography tools, die-level WAT measurements) if empty.
* **Yield Analysis:** Calculates individual wafer pass/fail rates and overall fab performance metrics.
* **Traceability Auditing:** Pulls complete chronological manufacturing audit logs for specific wafers.

## Prerequisites

* Python 3.8 or higher installed on your system.
* No external libraries or pip installations are required (uses standard Python built-in libraries: `sqlite3`, `random`, `datetime`).

## Installation & Usage

1. Save all three files (`database.py`, `analytics.py`, and `main.py`) in the same directory.
2. Run the application from your terminal:
   ```bash
   uv run python main.py
   ```