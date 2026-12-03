
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import pandas as pd

app = Flask(__name__)
CORS(app)

# Load the trained machine learning model
model = joblib.load("password_strength_model.pkl")

# Extract password features
def extract_features(password):
    return pd.DataFrame([{
        "length": len(password),
        "uppercase": sum("A" <= c <= "Z" for c in password),
        "lowercase": sum("a" <= c <= "z" for c in password),
        "special": sum(
            not (
                ("A" <= c <= "Z") or
                ("a" <= c <= "z") or
                ("0" <= c <= "9")
            )
            for c in password
        ),
        "numeric": sum("0" <= c <= "9" for c in password)
    }], columns=[
        "length", "uppercase", "lowercase", "special", "numeric"
    ])

# Home route
@app.route("/")
def home():
    return render_template("index.html")

# Password prediction API
@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("password"), str):
        return jsonify({"error": "Please provide a valid password."}), 400

    password = data["password"]

    if not password or not password.strip():
        return jsonify({"error": "Password cannot be empty."}), 400

    if len(password) > 256:
        return jsonify({"error": "Password must not exceed 256 characters."}), 400

    features = extract_features(password)

    prediction = int(model.predict(features)[0])

    labels = {
        0: "Weak",
        1: "Medium",
        2: "Strong"
    }

    return jsonify({
        "strength": labels[prediction],
        "class": prediction
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
