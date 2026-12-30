# Trial checks in SQL

When a clinical trial finishes, somebody has to go through the records and find everything that looks wrong before anyone is allowed to analyse them. A blood pressure that was left blank, a side effect that ended before it started, a patient who got the wrong dose for their group. Then they write to the hospital and ask about each one.

I had already built that in Python, in [trial-data-checks](https://github.com/maryclovers/trial-data-checks). But the job adverts I was reading kept asking for SQL, and it makes sense, because the records are already sitting in a database, so why take them out just to check them? So I built it again, 16 queries that do the looking inside the database and write the question for the hospital.

## How it did

15 of the 16 are the same checks as the Python, so I could mark one against the other. They agree on every single question. That is 37 questions on the trial as it was published, and 1,486 more on 10 copies where I had hidden mistakes on purpose. No differences on either.

The copies have 1,300 hidden mistakes in them and the SQL found 1,099, which is exactly what the Python found.

Number 16 is new, and it found something the Python never looked for.

> UNSCHEDULED 9.2 is entered 2 times, dated 2013-06-22 and 2013-09-22. Which one is right?

I found that one by accident. I thought every patient would have each visit number once, so I used the two together as the key for the visits table, and the database refused to load it. One patient has the same extra visit twice, three months apart. Each row looks completely normal on its own, you only see it when you group the rows by patient and visit and count them, and that is what `08_same_visit_twice.sql` does. So now it is 38 questions.

## How it works

`schema.sql` makes the database. Six tables hold the records for 306 patients, all linked by patient number, and two small tables hold the rules, like the highest and lowest blood pressure I will accept. The rules are in a table so that changing a limit means changing one row, and nobody has to touch the query.

The checks are in the `sql` folder, one file each, going from the easiest to the hardest. The first one is a plain `WHERE`. The last one works out what is normal for each patient and asks about any reading that is far from it.

There are two things I would expect somebody to ask me about.

The first is that I left the links between the tables switched off. A database can refuse any record if the patient is not on the list, and normally you want that. But a record with no patient is exactly the kind of mistake I am looking for, so if the database throws it away I never see it. I load everything and let `07_patient_not_on_the_list.sql` ask about it.

The second is the repeated side effects. If you just count matching rows you get 230 that look like duplicates, and 229 of them are really follow-ups on the same side effect with the same reference number. So I count reference numbers, because otherwise a hospital would get 229 questions about nothing.

## What to know before trusting it

It misses what the Python misses. If a blood pressure is wrong by a few points it still looks like a normal blood pressure. And the two agreeing only shows that I moved the checks over properly. It does not prove the checks are right, because both of them follow my rules.

Most of the 38 questions could have a perfectly ordinary answer, and only the hospital can say. It is also one small public trial that was published for practice, so another trial would need its own doses in the rules table. I wrote it for SQLite, which keeps the whole database in one file, and a few of the functions would have to change for PostgreSQL or SQL Server.

## Run it

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python build_database.py
python run_checks.py
python -m pytest
```

That makes `trial.db`, which you can open in [DB Browser for SQLite](https://sqlitebrowser.org) and look around, and it saves the questions in `questions.csv`. The 45 tests start with one made-up patient whose records are all fine, break one thing at a time, and check that the right question comes back.

If you want to run the comparison as well, put the Python project in the folder next to this one.

```bash
git clone https://github.com/maryclovers/trial-data-checks ../trial-data-checks
(cd ../trial-data-checks && python get_data.py)
python compare_with_python.py
```

Built by Clovers Akitoye with AI-assisted development. The data is the [CDISC](https://www.cdisc.org) pilot study, a public practice dataset from a trial of a xanomeline skin patch for Alzheimer's disease. I download one fixed version from the copy that [PHUSE](https://github.com/phuse-org/phuse-scripts) hosts under the MIT licence, and it is not stored in here.
