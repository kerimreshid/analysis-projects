"""Explore aggregate patterns in fictional patient admissions."""

import random

from dashboard_utils import bar_panel, line_panel, make_record, save_dashboard, save_project_data


def main() -> None:
    rng = random.Random(909)
    diagnoses = ["Respiratory", "Cardiac", "Orthopedic", "Digestive", "Other"]
    outcomes = ["Home", "Follow-up", "Transfer"]
    ages, diagnosis_counts, outcome_counts = [], [0] * 5, [0] * 3
    monthly = [0] * 12
    rows = []
    for index in range(720):
        month = index % 12
        age = min(94, max(18, round(rng.gauss(57, 17))))
        diagnosis = rng.choices(range(5), weights=[0.22, 0.20, 0.19, 0.17, 0.22])[0]
        stay = round(min(18, max(1, rng.gauss(2.5 + diagnosis * 0.45, 1.6))), 1)
        outcome = rng.choices(range(3), weights=[0.72, 0.23, 0.05])[0]
        rows.append([f"P{index + 1:05d}", f"2025-{month + 1:02d}", age,
                     diagnoses[diagnosis], stay, outcomes[outcome]])
        ages.append(age)
        diagnosis_counts[diagnosis] += 1
        outcome_counts[outcome] += 1
        monthly[month] += 1
    age_groups = ["18–39", "40–59", "60–74", "75+"]
    age_counts = [sum(18 <= age < 40 for age in ages), sum(40 <= age < 60 for age in ages),
                  sum(60 <= age < 75 for age in ages), sum(age >= 75 for age in ages)]
    save_project_data(
        "people_health.csv", "day_09_admissions", "patient_admission",
        [make_record(patient_id, date=month, category=diagnosis, segment=outcome,
                     metrics=[("age_years", age), ("length_of_stay_days", stay)])
         for patient_id, month, age, diagnosis, stay, outcome in rows],
    )
    save_dashboard(
        filename="day_09_healthcare_dashboard.svg",
        title="Admission patterns",
        subtitle="Synthetic, de-identified-style demo records  |  not clinical evidence or medical advice",
        kpis=[
            ("ADMISSIONS", f"{len(rows):,}", "fictional records"),
            ("AVERAGE AGE", f"{sum(ages) / len(ages):.1f}", "years"),
            ("AVG. LENGTH OF STAY", f"{sum(r[4] for r in rows) / len(rows):.1f}", "days"),
            ("HOME DISCHARGE", f"{100 * outcome_counts[0] / len(rows):.1f}%", "sample share"),
        ],
        panels=[
            line_panel("Monthly admissions", [f"2025-{m:02d}" for m in range(1, 13)], monthly, "Admissions"),
            bar_panel("Admission mix by diagnosis", diagnoses, diagnosis_counts),
            bar_panel("Discharge outcome", outcomes, outcome_counts),
            bar_panel("Admissions by age group", age_groups, age_counts),
        ],
    )
    print(f"Healthcare analysis complete: {len(rows)} fictional admissions.")


if __name__ == "__main__":
    main()

# insight:
# This script simulates a dataset of patient admissions, including age, diagnosis, length of stay, and discharge outcomes. It saves the data to a CSV file and generates a dashboard visualizing monthly admissions, diagnosis distribution, discharge outcomes, and age group distributions. The purpose is to illustrate aggregate patterns in healthcare data without providing clinical guidance or advice.