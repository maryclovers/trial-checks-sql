# Trial checks in SQL

16 SQL queries that search a clinical trial database for data entry mistakes and write the question to send back to the hospital.

15 of them repeat the checks in my Python project, [trial-data-checks](https://github.com/maryclovers/trial-data-checks). The two agree on every question they ask, on the trial as published and on 10 copies with mistakes hidden in them. The 16th is new, and it found a mistake that the Python version never looked for.

> UNSCHEDULED 9.2 is entered 2 times, dated 2013-06-22 and 2013-09-22. Which one is right?

## The problem

A trial team keeps its patient records in a database. Before anyone analyses them, someone has to find the blank readings, impossible dates and duplicate visits, and ask the hospital about each one. SQL does that inside the database, where the records already are.

## What I built

- **A database** in `schema.sql`. Six tables hold the records of 306 patients, linked by patient number. Two small tables hold the rules, such as the lowest and highest blood pressure I accept, so changing a limit means changing one row.
- **16 checks** in the `sql` folder, one per file, ordered from the simplest to the hardest. The first is a plain `WHERE`. The last works out what is usual for each patient and asks about readings far from it.
- **A comparison** in `compare_with_python.py`, which runs both versions on the same data and counts the differences.

## Results

| Data | Questions from SQL | Questions from Python | Differences |
|---|---|---|---|
| The trial as published | 37 | 37 | 0 |
| 10 copies with hidden mistakes | 1,486 | 1,486 | 0 |

These are the 15 checks that both versions have. The copies hold 1,300 hidden mistakes between them, and the SQL found 1,099, the same as the Python. The extra visit check takes the published trial to 38 questions.

## The duplicate visit

I expected each patient to have each visit number once, so the two together should have worked as the key for the visits table. The database refused, because one patient has the same extra visit twice, three months apart. Each row looks normal alone. It only shows when the rows are grouped by patient and visit number and counted, which is what `08_same_visit_twice.sql` does.

## Two decisions

**I left the links between tables switched off.** A database can refuse any record whose patient is not on the list. That would hide the mistake I am looking for, so I load everything and let `07_patient_not_on_the_list.sql` ask about it.

**I counted reference numbers for repeated side effects.** 230 side effects look like duplicates, and 229 of them are follow-ups that share one reference number. Counting rows would have sent 229 wasted questions.

## What it cannot do

- It misses what the Python version misses. A blood pressure that is wrong by a few points still looks normal.
- Agreement shows that I translated the checks correctly. It does not show that the checks themselves are right, because both versions follow the same rules.
- Most of the 38 questions could have an ordinary answer. Only the hospital can say.
- It is written for SQLite, which keeps the whole database in one file. A few functions would need changing for PostgreSQL or SQL Server.
- This is one small public trial, published for practice. The dose table would need new rows for another trial.

## Run it

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python build_database.py
python run_checks.py
python -m pytest
```

This makes `trial.db`, which opens in [DB Browser for SQLite](https://sqlitebrowser.org), and saves the questions in `questions.csv`. The 45 tests use one made-up patient whose records are fine, break one thing at a time, and expect the right question back.

To repeat the comparison, put the Python project in the folder next to this one.

```bash
git clone https://github.com/maryclovers/trial-data-checks ../trial-data-checks
(cd ../trial-data-checks && python get_data.py)
python compare_with_python.py
```

## Data and credit

The data is the [CDISC](https://www.cdisc.org) pilot study, a public example dataset from a trial of a xanomeline skin patch for Alzheimer's disease. I download one fixed version from the copy hosted by [PHUSE](https://github.com/phuse-org/phuse-scripts) under the MIT licence. It is not stored in this repository.

Built by Clovers Akitoye with AI-assisted development.
