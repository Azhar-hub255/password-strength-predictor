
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

# Remove missing passwords and labels
df = df.dropna(subset=["password", "strength"])

print("Valid records:", len(df))

print("\nChecking conflicting labels...")

# Find passwords that have more than one strength label
conflict_counts = (
    df.groupby("password", sort=False)["strength"]
    .nunique()
)

conflicting_passwords = conflict_counts[
    conflict_counts > 1
]

print(
    "Passwords with conflicting labels:",
    len(conflicting_passwords)
)

# Count how many records belong to conflicts
print(
    "Records involved in conflicts:",
    df["password"].isin(conflicting_passwords.index).sum()
)

print("\nChecking exact duplicate rows...")

print("Exact duplicate rows:", df.duplicated().sum())

print("\nStrength distribution:")
print(df["strength"].value_counts().sort_index())

print("\nINVESTIGATION COMPLETED!")
