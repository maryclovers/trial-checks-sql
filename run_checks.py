"""runs every query in the sql folder and saves the questions for the hospitals."""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
CHECKS = sorted((HERE / "sql").glob("*.sql"))


def run_check(database, check):
    """returns patient, records and question for everything one query finds."""
    return database.execute(check.read_text()).fetchall()


if __name__ == "__main__":
    if not (HERE / "trial.db").exists():
        raise SystemExit("no database yet. run python build_database.py first.")
    database = sqlite3.connect(HERE / "trial.db")

    questions = {}
    for check in CHECKS:
        found = run_check(database, check)
        print(f"{len(found):4}  {check.stem}")
        for patient, records, question in found:
            # two checks can notice the same record. the hospital only needs to hear about it once.
            questions.setdefault(records, (patient, records, question, check.stem))

    with open(HERE / "questions.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["patient", "records", "question", "check"])
        writer.writerows(questions.values())
    print(f"\n{len(questions)} questions, saved in questions.csv")
