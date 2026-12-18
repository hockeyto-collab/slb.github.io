"""Build a new daily issue from the project root, keeping past issues intact."""
import json
from pathlib import Path
from datetime import date
from subprocess import run
import sys

issue = Path(sys.argv[1])
article = json.loads(issue.read_text(encoding="utf-8"))
day = date.fromisoformat(article["date"])
edition = day.strftime("%Y%m%d")
if issue.resolve() != Path("daily", edition, "issue.json").resolve():
    raise ValueError("Use daily/YYYYMMDD/issue.json")
if article["number"] != f"{(day - date(2026, 12, 18)).days + 1:03d}":
    raise ValueError("Check issue number")
archive = json.loads(Path("daily/archive.json").read_text(encoding="utf-8"))
if any(entry["date"] == day.isoformat() for entry in archive):
    raise ValueError("Already published. Review the existing edition before making corrections.")
for script in ("daily_print.py", "daily_og.py", "daily.py"):
    run([sys.executable, str(Path(__file__).with_name(script)), str(issue)], check=True)
