
import pandas as pd

print("Loading original dataset...")

df = pd.read_csv("ML data.csv", header=None)

df.columns = [
    "password",
    "strength",
    "uppercase",
    "lowercase",
    "special",
    "numeric"
]

print("Original records:", len(df))

# Step 1: Remove missing passwords and labels
df = df.dropna(subset=["password", "strength"]).copy()

# Step 2: Standardize data types
df["password"] = df["password"].astype(str)
df["strength"] = pd.to_numeric(df["strength"])

# Step 3: Find passwords with conflicting labels
conflicts = (
    df.groupby("password", sort=False)["strength"]
    .nunique()
)

conflicting_passwords = conflicts[conflicts > 1].index

# Step 4: Remove conflicting passwords
df = df[~df["password"].isin(conflicting_passwords)].copy()

# Step 5: Remove duplicate password-label pairs
df = df.drop_duplicates(
    subset=["password", "strength"]
).copy()

print("\nExtracting fresh features...")

passwords = df["password"]

# Step 6: Recalculate features
df["length"] = passwords.str.len()
df["uppercase"] = passwords.str.count(r"[A-Z]")
df["lowercase"] = passwords.str.count(r"[a-z]")
df["special"] = passwords.str.count(r"[^A-Za-z0-9]")
df["numeric"] = passwords.str.count(r"[0-9]")

# Step 7: Select final columns
final_df = df[
    [
        "length",
        "uppercase",
        "lowercase",
        "special",
        "numeric",
        "strength"
    ]
].copy()

# Step 8: Save cleaned dataset
final_df.to_csv("cleaned_password_data.csv", index=False)

print("\nCLEANING COMPLETED!")
print("Final dataset shape:", final_df.shape)

print("\nStrength distribution:")
print(final_df["strength"].value_counts().sort_index())

print("\nMissing values:")
print(final_df.isnull().sum())

print("\nSaved as cleaned_password_data.csv")
