"""do the queries find the same things as my Python checks?

needs my trial-data-checks project in the folder next to this one, because the Python checks and the hidden mistakes live there.
it compares the trial as published, then the same 10 spoiled copies that project was scored on.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "trial-data-checks"))
try:
    from checks import rules
    from checks.load import load_trial, pick_sites
    from checks.plant import plant
    from checks.score import FINAL_SITES
except ImportError:
    raise SystemExit("put trial-data-checks in the folder next to this one first. the README says how.")

from build_database import make_database
from run_checks import CHECKS, run_check

# which Python function each query should agree with. same_visit_twice is new, so it has no partner.
PARTNER = {
    "01_reading_left_blank": rules.blank_with_no_reason,
    "02_recovered_without_end_date": rules.recovered_without_end_date,
    "03_outside_human_limits": rules.outside_human_limits,
    "04_date_missing_or_impossible": rules.date_missing_or_impossible,
    "05_event_ends_before_it_starts": rules.event_ends_before_it_starts,
    "06_event_ends_after_last_contact": rules.event_ends_after_last_contact,
    "07_patient_not_on_the_list": rules.patient_not_on_the_list,
    "09_same_reading_twice": rules.same_reading_twice,
    "10_same_event_twice": rules.same_event_twice,
    "11_wrong_dose_for_group": rules.wrong_dose_for_group,
    "12_dose_after_leaving": rules.dose_after_leaving,
    "13_blood_pressure_upside_down": rules.pressure_upside_down,
    "14_visits_out_of_order": rules.visits_out_of_order,
    "15_weight_jumps": rules.weight_jumps,
    "16_unlike_this_patient": rules.unlike_this_patient,
}


def ask_sql(trial):
    """every query, with the set of records in each question it asks."""
    database = make_database(trial)
    return {check.stem: {frozenset(records.split(" and ")) for _, records, _ in run_check(database, check)} for check in CHECKS}


def ask_python(trial):
    return {name: {frozenset(q["addresses"]) for q in check(trial)} for name, check in PARTNER.items()}


def differences(sql, python):
    return sum(len(sql[name] ^ python[name]) for name in PARTNER)


def flatten(answers):
    return {question for name in PARTNER for question in answers[name]}


if __name__ == "__main__":
    trial = load_trial(HERE.parent / "trial-data-checks" / "data")
    sql, python = ask_sql(trial), ask_python(trial)
    print(f"the trial as published. SQL asks {len(flatten(sql))} questions, Python asks {len(flatten(python))}, {differences(sql, python)} differences")

    final = pick_sites(trial, FINAL_SITES)
    before = flatten(ask_sql(final))
    caught = planted = asked = different = 0
    for seed in range(200, 210):
        spoiled, key = plant(final, seed)
        sql, python = ask_sql(spoiled), ask_python(spoiled)
        asked += len(flatten(sql))
        different += differences(sql, python)
        # anything it already said before i hid the mistakes does not count as a catch
        noticed = {record for question in flatten(sql) - before for record in question}
        caught += sum(bool(noticed & set(item["addresses"])) for item in key)
        planted += len(key)
    print(f"10 spoiled copies. SQL asks {asked} questions, {different} differences from Python")
    print(f"hidden mistakes found by SQL: {caught} of {planted}")
