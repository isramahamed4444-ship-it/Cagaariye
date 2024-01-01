import os
import random
import subprocess
from datetime import date, timedelta

FILE_PATH = "info.txt"
TZ_OFFSET = "+03:00"

# Year -> (target_commits, active_days, max_commits_per_day, seed)
YEAR_PLANS = {
    2024: (500, 220, 4, 2024),
    2025: (200, 120, 3, 2025),
}


def git_commit(message: str, commit_date: date, extra_files: list[str] | None = None) -> None:
    """Create a commit backdated to noon on commit_date."""
    if extra_files:
        subprocess.run(["git", "add", *extra_files], check=True)

    date_str = f"{commit_date.isoformat()}T12:00:00{TZ_OFFSET}"
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = date_str
    env["GIT_COMMITTER_DATE"] = date_str

    subprocess.run(
        [
            "git",
            "commit",
            "-q",
            "-a",
            "--allow-empty",
            "-m",
            message,
            "--date",
            date_str,
        ],
        env=env,
        check=True,
    )


def distribute_commits(
    year: int, target_commits: int, active_days: int, max_per_day: int, seed: int
) -> list[tuple[date, int]]:
    """Sample active_days in `year` and distribute target_commits across them."""
    rng = random.Random(seed)
    start = date(year, 1, 1)
    end = date(year, 12, 31)
    all_days = [start + timedelta(days=i) for i in range((end - start).days + 1)]

    chosen_days = sorted(rng.sample(all_days, active_days))
    counts = [1] * active_days

    remaining = target_commits - active_days
    while remaining > 0:
        idx = rng.randrange(active_days)
        if counts[idx] < max_per_day:
            counts[idx] += 1
            remaining -= 1

    return list(zip(chosen_days, counts))


def main() -> None:
    """Generate configured commits for 2024 and 2025."""
    # Stage script.py changes first so `-a` includes it on the first commit
    subprocess.run(["git", "add", "script.py"], check=True)

    for year, (target_commits, active_days, max_per_day, seed) in sorted(YEAR_PLANS.items()):
        schedule = distribute_commits(year, target_commits, active_days, max_per_day, seed)
        created = 0
        for day, count in schedule:
            for i in range(1, count + 1):
                msg = f"{day.isoformat()} commit {i}"
                with open(FILE_PATH, "w", encoding="utf-8") as f:
                    f.write(msg + "\n")
                git_commit(msg, day)
                created += 1
        print(f"{year}: generated {created} commits across {len(schedule)} active days.")


if __name__ == "__main__":
    main()
