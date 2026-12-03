
import pandas as pd

print("Loading dataset...")

df = pd.read_csv("ML data.csv", header=None)

df.columns = [
    "password",
    "strength",
    "uppercase",
    "lowercase",
    "special",
    "numeric"
]

print("Dataset loaded:", df.shape)

# Remove missing passwords for feature calculation
passwords = df["password"].dropna().astype(str)

print("\nExtracting features...")

# Vectorized feature extraction
features = pd.DataFrame(index=passwords.index)

features["length"] = passwords.str.len()

features["uppercase"] = passwords.str.count(r"[A-Z]")

features["lowercase"] = passwords.str.count(r"[a-z]")

features["special"] = passwords.str.count(r"[^A-Za-z0-9]")

features["numeric"] = passwords.str.count(r"[0-9]")

print("\nFEATURE SUMMARY:")
print(features.describe())

# Compare existing features
print("\nEXISTING FEATURE VERIFICATION:")

for column in ["uppercase", "lowercase", "special", "numeric"]:

    existing = pd.to_numeric(
        df.loc[passwords.index, column],
        errors="coerce"
    )

    calculated = features[column]

    valid = existing.notna()

    mismatches = (
        existing[valid] != calculated[valid]
    ).sum()

    print("\n", column.upper())
    print("Existing values:", valid.sum())
    print("Mismatches:", mismatches)

# Duplicate analysis
print("\nDUPLICATE PASSWORD ANALYSIS:")

valid_data = df.dropna(
    subset=["password", "strength"]
).copy()

print(
    "Duplicate passwords:",
    valid_data["password"].duplicated().sum()
)

conflicts = valid_data.groupby("password")["strength"].nunique()

print(
    "Conflicting strength labels:",
    (conflicts > 1).sum()
)

# Password length analysis
print("\nPASSWORD LENGTH CHECK:")

print(
    "Passwords longer than 32 characters:",
    (features["length"] > 32).sum()
)

print("\nFEATURE AUDIT COMPLETED!")
