import os
import random
import subprocess
from datetime import date, timedelta

FILE_PATH = "info.txt"
START_DATE = date(2026, 1, 1)
END_DATE = date(2026, 12, 17)  # 2026-12-18 already has the initial commit
TARGET_DAYS_BEFORE_TODAY = 299  # 299 + 2026-12-18 = 300 active days in 2026
TZ_OFFSET = "+03:00"
SEED = 2026


def git_commit(message: str, commit_date: date, files_to_add: list[str]) -> None:
    """Create a commit backdated to noon on commit_date."""
    subprocess.run(["git", "add", *files_to_add], check=True)

    date_str = f"{commit_date.isoformat()}T12:00:00{TZ_OFFSET}"
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = date_str
    env["GIT_COMMITTER_DATE"] = date_str

    subprocess.run(
        [
            "git",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            message,
            "--date",
            date_str,
        ],
        env=env,
        check=True,
    )


def generate_2026_commits() -> None:
    """Generate commits across 299 sampled 2026 days plus 2026-12-18 (300 total)."""
    rng = random.Random(SEED)

    total_days = (END_DATE - START_DATE).days + 1
    all_days = [START_DATE + timedelta(days=offset) for offset in range(total_days)]
    selected_days = sorted(rng.sample(all_days, TARGET_DAYS_BEFORE_TODAY))

    total_commits = 0
    for day in selected_days:
        commits_today = rng.randint(1, 5)
        for i in range(1, commits_today + 1):
            msg = f"{day.isoformat()} commit {i}"
            with open(FILE_PATH, "w", encoding="utf-8") as f:
                f.write(msg + "\n")
            git_commit(msg, day, [FILE_PATH])
            total_commits += 1

    # Include script.py and pattern.json on today's date (2026-12-18)
    today = date(2026, 12, 18)
    msg = f"{today.isoformat()} add 2026 commit script"
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        f.write(msg + "\n")
    git_commit(msg, today, [FILE_PATH, "script.py", "pattern.json"])
    total_commits += 1

    print(
        f"Generated {total_commits} commits across "
        f"{len(selected_days) + 1} active days in 2026 "
        f"({selected_days[0]} to {today})."
    )


if __name__ == "__main__":
    generate_2026_commits()
