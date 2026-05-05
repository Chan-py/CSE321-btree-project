import csv
import os


def load_dataset(csv_path):
    keys, records = [], []
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row = {k.strip().lower(): v for k, v in row.items()}
            sid = int(row.get("student id") or row.get("student_id"))
            records.append({
                "student_id": sid,
                "name": row.get("name", ""),
                "gender": row.get("gender", ""),
                "gpa": float(row.get("gpa", 0.0)),
                "height": float(row.get("height", 0.0)),
                "weight": float(row.get("weight", 0.0)),
            })
            keys.append(sid)
    return keys, records


def write_csv(filepath, rows, fieldnames, append=True):
    if not rows:
        return
    out_dir = os.path.dirname(filepath)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    file_exists = os.path.exists(filepath) and os.path.getsize(filepath) > 0
    mode = "a" if (append and file_exists) else "w"
    with open(filepath, mode, encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if mode == "w":
            w.writeheader()
        for r in rows:
            w.writerow(r)