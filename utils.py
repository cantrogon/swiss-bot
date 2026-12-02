import csv
import json
from pathlib import Path

def get_txt(file_path: str):
    with open(file_path, "r") as file:
        content = file.read()
    return content

def get_csv(file_path: str):
    with open(file_path, "r", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows

def add_csv(file_path: str, row: list):
    with open(file_path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)

def add_txt(file_path: str, text: str):
    with open(file_path, "a") as f:
        f.write(text + "\n")

def write_txt(file_path: str, text: str):
    with open(file_path, "w") as f:
        f.write(text)

def save_csv(filename, rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

def get_csv_as_dicts(path, has_header=True, fieldnames=None):
    with open(path, newline="") as f:
        if has_header:
            reader = csv.DictReader(f)
        else:
            if not fieldnames:
                raise ValueError("fieldnames must be provided if no header row")
            reader = csv.DictReader(f, fieldnames=fieldnames)
        return list(reader)

def dicts_to_rows(dicts, fieldnames=None):
    """
    Convert list of dicts into list-of-lists (rows).
    Returns [header_row, row1, row2, ...].

    - If fieldnames is given, use that order for the header and values.
    - Otherwise, use the keys from the first dict.
    """
    if not dicts:
        return []

    if fieldnames is None:
        fieldnames = list(dicts[0].keys())

    rows = [fieldnames]
    for d in dicts:
        rows.append([d.get(f, "") for f in fieldnames])

    return rows

def create_csv_if_missing(path, headers=None):
    """
    Create a CSV file only if it does not already exist.

    Args:
        path (str | Path): File path for the CSV.
        headers (list[str] | None): Optional header row to write when creating the file.

    Returns:
        bool: True if the file was created, False if it already existed.
    """
    path = Path(path)

    if path.exists():
        return False

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if headers:
            writer.writerow(headers)

    return True

def parse_number(s: str):
        s = s.strip()
        try:
            return int(s)
        except ValueError:
            try:
                return float(s)
            except ValueError:
                return s

def dicts_to_csv_rows(dicts, headers=None):
    if not dicts:
        return [headers] if headers else []

    if headers is None:
        headers = []
        for d in dicts:
            for k in d:
                if k not in headers:
                    headers.append(k)

    rows = [headers]
    for d in dicts:
        rows.append([d.get(h, "") for h in headers])

    return rows

def save_json(data, filename):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)


def load_json(filename):
    with open(filename, "r") as file:
        return json.load(file)
