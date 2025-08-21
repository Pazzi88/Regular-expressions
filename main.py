from pprint import pprint
import csv
import re


def normalize_name(row):
    fio = " ".join(row[:3]).split()
    fio += [""] * (3 - len(fio))
    row[:3] = fio[:3]
    return row


def normalize_phone(phone: str) -> str:
    pattern = re.compile(
        r"(?:\+7|8)?\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})"
        r"(?:\s*\(?\s*(?:доб\.?|ext\.?|добавочный)\s*(\d+)\)?)?",
        re.IGNORECASE,
    )

    def repl(m: re.Match) -> str:
        base = f"+7({m.group(1)}){m.group(2)}-{m.group(3)}-{m.group(4)}"
        ext = m.group(5)
        return f"{base} доб.{ext}" if ext else base

    return pattern.sub(repl, phone).strip()


def merge_duplicates(rows):
    merged = {}
    for row in rows:
        key = (row[0], row[1])
        if key not in merged:
            merged[key] = row
        else:
            cur = merged[key]
            merged[key] = [cur[i] or row[i] for i in range(len(row))]
    return list(merged.values())


with open("db/phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

pprint(contacts_list)

header, data = contacts_list[0], contacts_list[1:]
data = [normalize_name(r) for r in data]
for r in data:
    r[5] = normalize_phone(r[5])
data = merge_duplicates(data)
result = [header] + data

with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=",")
    datawriter.writerows(result)