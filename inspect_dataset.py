
import pandas as pd

# Load dataset without headers
df = pd.read_csv("ML data.csv", header=None)

# Assign column names
df.columns = [
    "password",
    "strength",
    "uppercase",
    "lowercase",
    "special",
    "numeric"
]

# Display first 10 records
print("\nFIRST 10 RECORDS:")
print(df.head(10))

# Dataset shape
print("\nDATASET SHAPE:")
print(df.shape)

# Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())

# Check duplicate records
print("\nDUPLICATE RECORDS:")
print(df.duplicated().sum())

# Check strength distribution
print("\nSTRENGTH DISTRIBUTION:")
print(df["strength"].value_counts().sort_index())

# Check data types
print("\nDATA TYPES:")
print(df.dtypes)


print("\nMISSING VALUE PATTERNS:")
print(df.isnull().value_counts())

print("\nNON-MISSING VALUES PER COLUMN:")
print(df.notnull().sum())

print("\nEXAMPLES OF ROWS WITH MISSING FEATURES:")
missing_rows = df[df.isnull().any(axis=1)]

print(
    missing_rows[
        ["strength", "uppercase", "lowercase", "special", "numeric"]
    ].head(15)
)

print("\nPASSWORD LENGTH STATISTICS:")
print(df["password"].str.len().describe())

print("\nSTRENGTH LABELS:")
print(df["strength"].unique())
