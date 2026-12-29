"""Generate synthetic data and dashboards for days 1 through 50."""

from project_runner import run_project


if __name__ == "__main__":
    for day in range(1, 51):
        run_project(day)