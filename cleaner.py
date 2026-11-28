import csv
import re
from datetime import datetime
from pathlib import Path

# Date formats we try, in order. Dates like 01/07/2026 are read as MONTH/DAY (US style).
DATE_FORMATS = [
    "%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%m-%d-%Y",
    "%b %d %Y", "%b %d, %Y", "%B %d %Y", "%B %d, %Y", "%d %b %Y",
]


def clean_name(value):
    name = " ".join(value.split()).title()
    return (name, None) if name else ("", "Missing name")


def clean_email(value):
    email = value.strip().lower()
    if not email:
        return "", "Missing email"
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return email, "Invalid email"
    return email, None


def clean_phone(value):
    digits = re.sub(r"\D", "", value)
    if not digits:
        return "", "Missing phone"
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}", None
    return value.strip(), "Unusual phone number"


def clean_date(value):
    text = value.strip()
    if not text:
        return "", "Missing date"
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d"), None
        except ValueError:
            pass
    return text, "Unrecognized date"


def clean_amount(value):
    text = value.strip()
    if not text:
        return "", "Missing amount"
    try:
        number = float(text.replace("$", "").replace(",", "").strip())
        return f"{number:.2f}", None
    except ValueError:
        return "", f"Amount is not a number ({text})"


CLEANERS = {
    "name": clean_name,
    "email": clean_email,
    "phone": clean_phone,
    "date": clean_date,
    "amount": clean_amount,
}


def column_kind(header):
    # Guess what a column contains from its header
    h = header.strip().lower()
    if "email" in h:
        return "email"
    if "phone" in h or "mobile" in h:
        return "phone"
    if "date" in h:
        return "date"
    if any(word in h for word in ("amount", "price", "total", "paid")):
        return "amount"
    if "name" in h:
        return "name"
    return "text"


def main():
    path = Path(input("CSV file to clean: ").strip().strip('"'))

    if not path.is_file():
        print("That file doesn't exist.")
        return

    with path.open(newline="", encoding="utf-8-sig") as f:
        all_rows = list(csv.reader(f))

    if not all_rows:
        print("The file is empty.")
        return

    headers = [h.strip() for h in all_rows[0]]
    kinds = [column_kind(h) for h in headers]
    name_index = kinds.index("name") if "name" in kinds else None
    email_index = kinds.index("email") if "email" in kinds else None

    cleaned_rows, issues = [], []
    seen = set()
    blank_count = duplicate_count = 0

    # Row 1 is the header, so data starts at row 2 (matches what you see in Excel)
    for number, row in enumerate(all_rows[1:], start=2):
        row = (row + [""] * len(headers))[:len(headers)]

        if not any(cell.strip() for cell in row):
            blank_count += 1
            continue

        new_row, problems = [], []
        for value, kind in zip(row, kinds):
            if kind in CLEANERS:
                result, problem = CLEANERS[kind](value)
            else:
                result, problem = " ".join(value.split()), None
            new_row.append(result)
            if problem:
                problems.append(problem)

        # Duplicates: same email if it's valid, otherwise same name
        key = None
        if email_index is not None and new_row[email_index] and "Invalid email" not in problems:
            key = new_row[email_index]
        elif name_index is not None and new_row[name_index]:
            key = new_row[name_index].lower()

        if key and key in seen:
            duplicate_count += 1
            continue
        if key:
            seen.add(key)

        cleaned_rows.append(new_row)
        if problems:
            label = new_row[name_index] if name_index is not None else new_row[0]
            issues.append([number, label or "(blank)", "; ".join(problems)])

    cleaned_path = path.with_name(f"{path.stem}-cleaned.csv")
    with cleaned_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(cleaned_rows)

    print("\nDone!")
    print(f"  Rows read:            {len(all_rows) - 1}")
    print(f"  Blank rows removed:   {blank_count}")
    print(f"  Duplicates removed:   {duplicate_count}")
    print(f"  Rows kept:            {len(cleaned_rows)}")
    print(f"  Cleaned file:         {cleaned_path.name}")

    if issues:
        issues_path = path.with_name(f"{path.stem}-issues.csv")
        with issues_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Original row", "Name", "Problem"])
            writer.writerows(issues)
        print(f"  Rows needing review:  {len(issues)}  (see {issues_path.name})")


main()