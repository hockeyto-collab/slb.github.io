"""Validate one published public Nadaum issue and update the newest-first archive.

Usage from repository root:
  python3 nadaum/publish.py nadaum/YYYYMMDD.json

The script only writes nadaum/issues.json. Render and verify PDF/PNG before
invocation; commit only the selected dated issue and the archive.
"""
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
import json
import sys

CATEGORIES = {"취향", "라이프스타일", "지역사회", "어울림", "자기다움", "유산"}


def require(test, message):
    if not test:
        raise ValueError(message)


def valid(value):
    return isinstance(value, str) and bool(value.strip())


def link(value):
    if not valid(value):
        return False
    url = urlsplit(value)
    return url.scheme in ("http", "https") and url.hostname and not url.username and not url.password


def validate(data, path):
    day = date.fromisoformat(data["date"])
    code = day.strftime("%Y%m%d")
    require(path.resolve() == (Path("nadaum") / (code + ".json")).resolve(), "Wrong issue path")
    require(all(valid(data.get(k)) for k in ("question", "lead", "decision")), "Missing issue copy")
    items = data.get("items", [])
    require(isinstance(items, list) and 3 <= len(items) <= 10, "Need 3–10 genuine items")
    if len(items) < 10:
        require(valid(data.get("coverage")), "Explain the coverage gap; never invent items")
    require(len({i["url"] for i in items}) == len(items), "Duplicate primary sources")
    for n, item in enumerate(items, 1):
        require(item.get("category") in CATEGORIES, f"Wrong category #{n}")
        require(isinstance(item.get("regions"), list) and item["regions"] and
                all(valid(r) for r in item["regions"]), f"Missing region #{n}")
        require(all(valid(item.get(k)) for k in ("title", "status", "brief", "check",
                    "fact", "action", "dateLabel", "source")), f"Missing item text #{n}")
        require(link(item["url"]) and (not item.get("support") or link(item["support"])),
                f"Invalid source URL #{n}")
    for suffix, signature in ((".pdf", b"%PDF-"), (".png", b"\x89PNG\r\n\x1a\n"), ("-cover.png", b"\x89PNG\r\n\x1a\n")):
        file = path.with_name(code + suffix)
        require(file.is_file() and file.read_bytes().startswith(signature), "Missing or invalid " + str(file))
    for suffix in ("-quote.png", "-top3.png"):
        optional = path.with_name(code + suffix)
        if optional.exists():
            require(optional.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), "Invalid visual " + suffix)
    return day.isoformat()


def main():
    require(len(sys.argv) == 2, "Pass nadaum/YYYYMMDD.json")
    path = Path(sys.argv[1])
    data = json.loads(path.read_text(encoding="utf-8"))
    iso = validate(data, path)
    archive = Path("nadaum/issues.json")
    rows = json.loads(archive.read_text(encoding="utf-8")) if archive.exists() else []
    require(isinstance(rows, list), "Invalid archive")
    require(all(valid(row.get("question")) and date.fromisoformat(row["date"]) for row in rows),
            "Invalid archive row")
    rows = [row for row in rows if row["date"] != iso]
    rows.append({"date": iso, "question": data["question"]})
    rows.sort(key=lambda row: row["date"], reverse=True)
    require(len({row["date"] for row in rows}) == len(rows), "Duplicate archive dates")
    archive.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Validated:", iso, len(data["items"]), "items, archive:", len(rows))


if __name__ == "__main__":
    main()
