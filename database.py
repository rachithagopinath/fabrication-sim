from datetime import datetime, timedelta
import random
import sqlite3

DB_NAME = "semiconductor_fab.db"

def initialize_database():
    """Sets up the SQLite database schema for Semiconductor Fabrication and WAT."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Enable Foreign Key support in SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Wafers Table
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS Wafers (
        wafer_id TEXT PRIMARY KEY,
        lot_number TEXT NOT NULL,
        wafer_diameter_mm INTEGER CHECK(wafer_diameter_mm IN (200, 300)),
        substrate_material TEXT NOT NULL,
        process_node_nm INTEGER NOT NULL,
        manufacturing_date DATE,
        status TEXT CHECK(status IN ('In-Process', 'WAT Completed', 'Scrapped'))
    );
    """
    )

    # 2. Process Logs Table
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS ProcessLogs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        wafer_id TEXT NOT NULL,
        step_name TEXT NOT NULL,
        tool_id TEXT NOT NULL,
        chamber_temp_c REAL,
        gas_flow_rate_sccm REAL,
        timestamp DATETIME,
        FOREIGN KEY (wafer_id) REFERENCES Wafers (wafer_id) ON DELETE CASCADE
    );
    """
    )

    # 3. WAT Metrics Table
    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS WAT_Metrics (
        metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
        wafer_id TEXT NOT NULL,
        die_position_x INTEGER NOT NULL,
        die_position_y INTEGER NOT NULL,
        threshold_voltage_v REAL,
        leakage_current_nA REAL,
        sheet_resistance_ohm REAL,
        pass_fail_flag TEXT CHECK(pass_fail_flag IN ('PASS', 'FAIL')),
        FOREIGN KEY (wafer_id) REFERENCES Wafers (wafer_id) ON DELETE CASCADE
    );
    """
    )

    conn.commit()
    conn.close()

def seed_database():
    """Populates the database with realistic manufacturing data if empty."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Wafers")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    print("[*] Seeding database with semiconductor manufacturing data...")

    substrates = ["Silicon", "Silicon-On-Insulator (SOI)", "Gallium Nitride"]
    tools = ["LITHO-ASML-01", "ETCH-LAM-04", "IMPLANT-AMAT-02", "CMP-APPLIED-01"]

    wafers_data = []
    process_logs_data = []
    wat_metrics_data = []

    start_date = datetime.now() - timedelta(days=30)

    for i in range(1, 11):
        wafer_id = f"WFR-2026-00{i}"
        lot_number = f"LOT-7nm-0{1 if i <= 5 else 2}"
        substrate = random.choice(substrates)
        status = "WAT Completed" if i < 9 else "Scrapped"

        wafers_data.append(
            (
                wafer_id,
                lot_number,
                300,
                substrate,
                7,
                start_date.strftime("%Y-%m-%d"),
                status,
            )
        )

        for step_idx, step in enumerate(
            [
                "Photolithography",
                "Plasma Etching",
                "Ion Implantation",
                "Chemical Mechanical Planarization",
            ]
        ):
            log_time = start_date + timedelta(days=step_idx, hours=i)
            process_logs_data.append(
                (
                    wafer_id,
                    step,
                    random.choice(tools),
                    round(random.uniform(20.0, 450.0), 2),
                    round(random.uniform(50.0, 500.0), 2),
                    log_time.strftime("%Y-%m-%d %H:%M:%S"),
                )
            )

        for x in range(1, 4):
            for y in range(1, 4):
                vt = round(
                    random.uniform(0.35, 0.45)
                    if status != "Scrapped"
                    else random.uniform(0.55, 0.70),
                    3,
                )
                ioff = round(
                    random.uniform(1.0, 5.0)
                    if status != "Scrapped"
                    else random.uniform(12.0, 25.0),
                    2,
                )
                rs = round(random.uniform(50.0, 75.0), 2)
                pass_fail = "PASS" if (vt <= 0.50 and ioff <= 10.0) else "FAIL"

                wat_metrics_data.append(
                    (wafer_id, x, y, vt, ioff, rs, pass_fail)
                )

    cursor.executemany(
        "INSERT INTO Wafers VALUES (?, ?, ?, ?, ?, ?, ?)", wafers_data
    )
    cursor.executemany(
        "INSERT INTO ProcessLogs (wafer_id, step_name, tool_id, chamber_temp_c, gas_flow_rate_sccm, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
        process_logs_data,
    )
    cursor.executemany(
        "INSERT INTO WAT_Metrics (wafer_id, die_position_x, die_position_y, threshold_voltage_v, leakage_current_nA, sheet_resistance_ohm, pass_fail_flag) VALUES (?, ?, ?, ?, ?, ?, ?)",
        wat_metrics_data,
    )

    conn.commit()
    conn.close()
    print("[+] Database successfully populated!")