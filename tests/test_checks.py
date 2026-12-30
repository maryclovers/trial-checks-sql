"""one made-up patient whose records are all fine. each test breaks one thing and expects one question."""
import sqlite3
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE))
from run_checks import CHECKS, run_check

WEIGHTS = [70, 70.5, 71, 70.2, 69.8, 70.4]


@pytest.fixture
def database():
    db = sqlite3.connect(":memory:")
    db.executescript((HERE / "schema.sql").read_text())
    db.execute("INSERT INTO patients VALUES ('P1', '701', 'Placebo', '2013-06-10')")
    db.execute("INSERT INTO doses VALUES (1, 'EX:P1:1', 'P1', 0, '2013-06-09')")
    db.execute("INSERT INTO departures VALUES (1, 'P1', 'DISPOSITION EVENT', '2013-06-10')")
    # one rash, followed up once. two rows and one reference number
    rash = "'P1', 'E01', 'RASH', '2013-02-01', '2013-02-20', 'MILD'"
    db.execute(f"INSERT INTO side_effects VALUES (1, 'AE:P1:1', {rash}, 'NOT RECOVERED/NOT RESOLVED')")
    db.execute(f"INSERT INTO side_effects VALUES (2, 'AE:P1:2', {rash}, 'RECOVERED/RESOLVED')")
    number = 0
    for visit, weight in enumerate(WEIGHTS, start=1):
        db.execute("INSERT INTO visits VALUES (?, ?, 'P1', ?, ?, ?)", (visit, f"SV:P1:{visit}", visit, f"VISIT {visit}", f"2013-0{visit}-10"))
        for test, timepoint, value, unit in [("WEIGHT", None, weight, "kg"), ("SYSBP", 1, 132, "mmHg"), ("SYSBP", 2, 128, "mmHg"),
                                             ("DIABP", 1, 78, "mmHg"), ("DIABP", 2, 80, "mmHg"), ("TEMP", None, 36.8, "C")]:
            number += 1
            db.execute("INSERT INTO readings VALUES (?, ?, 'P1', ?, ?, ?, ?, ?, ?, NULL)",
                       (number, f"VS:P1:{number}", visit, f"VISIT {visit}", timepoint, test, value, unit))
    return db


def asked(db):
    """how many questions each check asks, leaving out the quiet ones."""
    found = {check.stem[3:]: run_check(db, check) for check in CHECKS}
    for rows in found.values():
        # joining text to a blank gives a blank, so a question could vanish without anyone noticing
        assert all(patient and records and question for patient, records, question in rows)
    return {name: len(rows) for name, rows in found.items() if rows}


def test_tidy_patient_gets_no_questions(database):
    assert asked(database) == {}


@pytest.mark.parametrize("change, expected", [
    ("UPDATE readings SET value = NULL WHERE id = 1", "reading_left_blank"),
    ("UPDATE readings SET value = NULL, status = 'LOST' WHERE id = 1", "reading_left_blank"),
    ("UPDATE side_effects SET end_date = NULL WHERE id = 2", "recovered_without_end_date"),
    ("UPDATE side_effects SET start_date = NULL WHERE id = 1", "date_missing_or_impossible"),
    ("UPDATE side_effects SET start_date = '2013-02-30', end_date = '2013-03-05' WHERE id = 1", "date_missing_or_impossible"),
    ("UPDATE side_effects SET end_date = '2013-02-31' WHERE id = 1", "date_missing_or_impossible"),
    ("UPDATE visits SET visit_date = NULL WHERE id = 3", "date_missing_or_impossible"),
    ("UPDATE side_effects SET end_date = '2012-02-20' WHERE id = 1", "event_ends_before_it_starts"),
    ("UPDATE side_effects SET end_date = '2013-01' WHERE id = 1", "event_ends_before_it_starts"),
    ("UPDATE side_effects SET end_date = '2014-02-20' WHERE id = 1", "event_ends_after_last_contact"),
    ("INSERT INTO visits VALUES (99, 'SV:P9:1', 'P9', 1, 'VISIT 1', '2013-01-10')", "patient_not_on_the_list"),
    ("INSERT INTO doses VALUES (99, 'EX:P9:1', 'P9', 0, '2013-01-10')", "patient_not_on_the_list"),
    ("INSERT INTO visits VALUES (99, 'SV:P1:1.1', 'P1', 1.1, 'EXTRA', '2013-01-12'), (100, 'SV:P1:1.1', 'P1', 1.1, 'EXTRA', '2013-04-12')", "same_visit_twice"),
    ("INSERT INTO readings VALUES (99, 'VS:P1:99', 'P1', 1, 'VISIT 1', NULL, 'TEMP', 36.8, 'C', NULL)", "same_reading_twice"),
    ("UPDATE side_effects SET reference = 'E02' WHERE id = 1", "same_event_twice"),
    ("UPDATE doses SET dose_mg = 54", "wrong_dose_for_group"),
    ("UPDATE doses SET dose_mg = NULL", "wrong_dose_for_group"),
    ("UPDATE doses SET end_date = '2013-06-11'", "dose_after_leaving"),
    ("INSERT INTO departures VALUES (99, 'P1', 'OTHER EVENT', '2013-08-01'); UPDATE doses SET end_date = '2013-07-01'", "dose_after_leaving"),
    ("UPDATE readings SET value = CASE test WHEN 'SYSBP' THEN 100 ELSE 101 END WHERE visit_number = 1 AND timepoint = 1", "blood_pressure_upside_down"),
    ("UPDATE readings SET value = 100 WHERE visit_number = 1 AND timepoint = 1", "blood_pressure_upside_down"),
    ("UPDATE visits SET visit_date = '2012-03-10' WHERE id = 3", "visits_out_of_order"),
    ("UPDATE readings SET value = 80 WHERE id = 7", "weight_jumps"),
    ("UPDATE readings SET value = 80 WHERE test = 'WEIGHT' AND visit_number = 5", "weight_jumps"),
    ("UPDATE readings SET value = 190 WHERE id = 8", "unlike_this_patient"),
    ("UPDATE readings SET value = 190 WHERE test = 'SYSBP' AND visit_number = 2", "unlike_this_patient"),  # two odd readings, one visit
])
def test_each_mistake_gets_one_question(database, change, expected):
    database.executescript(change)
    assert asked(database) == {expected: 1}


def test_reading_no_adult_could_have(database):
    database.execute("UPDATE readings SET value = 368 WHERE id = 6")
    assert asked(database) == {"outside_human_limits": 1, "unlike_this_patient": 1}


def test_weight_is_judged_as_a_share_of_the_usual(database):
    # 20 kg is under the limit as a number and over it as a percentage
    database.execute("UPDATE readings SET value = 50 WHERE id = 7")
    assert asked(database) == {"weight_jumps": 1, "unlike_this_patient": 1}


def test_a_blank_visit_date_does_not_hide_the_next_one(database):
    database.executescript("UPDATE visits SET visit_date = NULL WHERE id = 3; UPDATE visits SET visit_date = '2013-02-01' WHERE id = 4")
    assert asked(database) == {"date_missing_or_impossible": 1, "visits_out_of_order": 1}


@pytest.mark.parametrize("harmless", [
    "UPDATE readings SET value = NULL, status = 'NOT DONE' WHERE id = 1",
    "UPDATE side_effects SET start_date = '2013-02' WHERE id = 1",               # part of a date is allowed
    "UPDATE side_effects SET end_date = NULL WHERE id = 1",                      # still going on
    "UPDATE side_effects SET end_date = '2013-06-10' WHERE id = 1",              # ended on the day of last contact
    "INSERT INTO visits VALUES (99, 'SV:P1:1.1', 'P1', 1.1, 'EXTRA', '2013-05-01')",  # extra visits have no order
    "INSERT INTO departures VALUES (99, 'P1', 'OTHER EVENT', '2013-01-01')",
    "INSERT INTO departures VALUES (99, 'P1', 'DISPOSITION EVENT', '2013-03-01')",  # the last one is the one that counts
    "UPDATE side_effects SET end_date = '2013-02' WHERE id = 1",                 # ended the same month it started
    "DELETE FROM readings WHERE visit_number > 3; UPDATE readings SET value = 80 WHERE id = 7",  # three weights are too few to judge
    "UPDATE readings SET value = 84 WHERE id = 2",                               # one low reading must not become the usual
    "UPDATE readings SET value = 74 WHERE id = 7",                               # 4% is an ordinary change
    "UPDATE readings SET value = value + 15 WHERE test = 'WEIGHT' AND visit_number >= 4",  # a real change stays changed
])
def test_ordinary_things_are_left_alone(database, harmless):
    database.executescript(harmless)
    assert asked(database) == {}


def test_high_dose_group_can_have_both_doses(database):
    database.execute("UPDATE patients SET treatment_group = 'Xanomeline High Dose'")
    for dose in (54, 81):
        database.execute("UPDATE doses SET dose_mg = ?", (dose,))
        assert asked(database) == {}


def test_limits_are_read_from_the_table(database):
    database.execute("UPDATE reading_limits SET highest = 130 WHERE test = 'SYSBP'")
    assert asked(database) == {"outside_human_limits": 6}


def test_checks_never_change_the_data(database):
    before = list(database.iterdump())
    asked(database)
    assert list(database.iterdump()) == before
