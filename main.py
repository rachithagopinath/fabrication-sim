from analytics import run_yield_analysis_queries
from database import initialize_database, seed_database


def main():
    print("[*] Starting Semiconductor Database Management System...")
    initialize_database()
    seed_database()
    print()
    run_yield_analysis_queries()


if __name__ == "__main__":
    main()