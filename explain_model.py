
"""
Explains what the saved model actually learned.

All three models in train_model.py reached 100% test accuracy, which looked
too good, so this script checks why:
  1. Does any combination of the five features map to more than one label?
  2. What rules does the saved model use?
  3. How often does the label simply match a length bucket?

Run after prepare_dataset.py and train_model.py.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text

FEATURES = ["length", "uppercase", "lowercase", "special", "numeric"]

df = pd.read_csv("cleaned_password_data.csv")
model = joblib.load("password_strength_model.pkl")

print("Saved model:", type(model).__name__)

# 1. Are the labels a pure function of the features?
labels_per_vector = df.groupby(FEATURES)["strength"].nunique()
print("\nDistinct feature combinations:", len(labels_per_vector))
print("Combinations with more than one label:", int((labels_per_vector > 1).sum()))

# 2. Rules used by the saved model (or by a fresh tree if it is not a tree)
tree = model if isinstance(model, DecisionTreeClassifier) else \
    DecisionTreeClassifier(random_state=42).fit(df[FEATURES], df["strength"])

print("\nDecision rules (depth", tree.get_depth(), ", leaves", tree.get_n_leaves(), "):")
print(export_text(tree, feature_names=FEATURES))

importances = pd.Series(tree.feature_importances_, index=FEATURES)
print("Feature importances:")
print(importances.sort_values(ascending=False).round(4).to_string())

# 3. Compare the labels with plain length buckets
bucket = np.select([df["length"] <= 7, df["length"] <= 13], [0, 1], 2)
matches = int((bucket == df["strength"]).sum())
print("\nLabel equals length bucket (1-7 weak, 8-13 medium, 14+ strong):",
      matches, "of", len(df), f"({matches / len(df):.4%})")
