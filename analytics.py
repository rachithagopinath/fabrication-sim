import sqlite3

DB_NAME = "semiconductor_fab.db"

def run_yield_analysis_queries():
    """Executes SQL queries to calculate die yield rates and parametric performance."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    print("=================================================================")
    print("                     SEMICONDUCTOR YIELD REPORT                  ")
    print("=================================================================\n")

    # Query 1: Calculate Wafer Yield Percentage
    print("--- 1. Wafer Die Yield Analysis ---")
    query_yield = """
    SELECT 
        wafer_id,
        COUNT(*) as total_dies_tested,
        SUM(CASE WHEN pass_fail_flag = 'PASS' THEN 1 ELSE 0 END) as passed_dies,
        ROUND(CAST(SUM(CASE WHEN pass_fail_flag = 'PASS' THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) as yield_percentage
    FROM WAT_Metrics
    GROUP BY wafer_id;
    """
    cursor.execute(query_yield)
    for row in cursor.fetchall():
        print(
            f"Wafer: {row[0]} | Total Tested: {row[1]} | Passed: {row[2]} | Yield: {row[3]}%"
        )

    # Query 2: Aggregate Parameter Summary (Vt & Leakage Current)
    print("\n--- 2. Fab-Wide Electrical Parameters (WAT Summary) ---")
    query_wat_stats = """
    SELECT 
        ROUND(AVG(threshold_voltage_v), 3) as avg_vt,
        ROUND(MIN(threshold_voltage_v), 3) as min_vt,
        ROUND(MAX(threshold_voltage_v), 3) as max_vt,
        ROUND(AVG(leakage_current_nA), 2) as avg_leakage
    FROM WAT_Metrics
    WHERE pass_fail_flag = 'PASS';
    """
    cursor.execute(query_wat_stats)
    stats = cursor.fetchone()
    print(
        f"Passed Dies Average Vt: {stats[0]} V (Min: {stats[1]} V, Max: {stats[2]} V)"
    )
    print(f"Passed Dies Average Leakage Current (Ioff): {stats[3]} nA")

    # Query 3: Process Log Audit Trail for a specific Wafer
    print("\n--- 3. Traceability Audit Log (Wafer WFR-2026-001) ---")
    query_traceability = """
    SELECT step_name, tool_id, chamber_temp_c, timestamp
    FROM ProcessLogs
    WHERE wafer_id = 'WFR-2026-001'
    ORDER BY timestamp ASC;
    """
    cursor.execute(query_traceability)
    for row in cursor.fetchall():
        print(
            f"[{row[3]}] Step: {row[0]} | Tool: {row[1]} | Temp: {row[2]}°C"
        )

    conn.close()