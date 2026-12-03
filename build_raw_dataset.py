
"""
Builds "ML data.csv" (the raw file every other script expects) from the
public copy of the Kaggle "Password Strength Classifier" dataset.

The public copy is a normal CSV with a header row and two columns
(password, strength). The project scripts expect a headerless file with
six columns: password, strength, uppercase, lowercase, special, numeric.

What this script does:
  1. Reads the public CSV with Python's csv module (pandas stops on the
     first malformed row).
  2. Skips the header row.
  3. Drops malformed rows. These rows have 5 or 7 fields because they come
     from a different leak format (name, email, IP, password, strength).
     They contain personal data, so they are dropped and never printed.
  4. Fills the four feature columns using Python's built-in string methods
     (str.isupper, str.islower, str.isdigit, str.isalnum). These are only the
     "existing" features; prepare_dataset.py recalculates them with regex,
     and audit_features.py compares the two.
  5. Writes a headerless "ML data.csv".

Usage:
    python build_raw_dataset.py "data_source/Password Strength.csv"
"""

import csv
import sys

source = sys.argv[1] if len(sys.argv) > 1 else "data_source/Password Strength.csv"
target = "ML data.csv"

kept = 0
malformed = 0
bad_label = 0

with open(source, encoding="utf-8", newline="") as src, \
        open(target, "w", encoding="utf-8", newline="") as out:

    reader = csv.reader(src)
    writer = csv.writer(out)

    header = next(reader)
    print("Source header:", header)

    for row in reader:

        if len(row) != 2:
            malformed += 1
            continue

        password, strength = row

        if strength not in {"0", "1", "2"}:
            bad_label += 1
            continue

        writer.writerow([
            password,
            strength,
            sum(c.isupper() for c in password),
            sum(c.islower() for c in password),
            sum(not c.isalnum() for c in password),
            sum(c.isdigit() for c in password),
        ])
        kept += 1

print("Rows written:", kept)
print("Malformed rows dropped:", malformed)
print("Rows with an invalid label dropped:", bad_label)
print("Saved as", target)
