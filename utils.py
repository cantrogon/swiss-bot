import csv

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

        import csv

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
