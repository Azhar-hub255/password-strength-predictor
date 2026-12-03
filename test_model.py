
import joblib
import pandas as pd

# Load trained model
model = joblib.load("password_strength_model.pkl")

# Feature extraction function
def extract_features(password):

    return pd.DataFrame([{
        "length": len(password),
        "uppercase": sum(c.isupper() for c in password),
        "lowercase": sum(c.islower() for c in password),
        "special": sum(not c.isalnum() for c in password),
        "numeric": sum(c.isdigit() for c in password)
    }])

# Prediction function
def predict_strength(password):

    features = extract_features(password)

    prediction = model.predict(features)[0]

    labels = {
        0: "Weak",
        1: "Medium",
        2: "Strong"
    }

    return labels[int(prediction)]

# Test with dummy passwords only
test_passwords = [
    "abc123",
    "hello2026",
    "Xy9@pL2#mQ8!"
]

print("\nPASSWORD STRENGTH PREDICTIONS\n")

for password in test_passwords:

    result = predict_strength(password)

    print("Password:", "*" * len(password))
    print("Predicted strength:", result)
    print("-" * 35)
