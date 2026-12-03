
import pytest

from app import app, extract_features


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def predict(client, payload):
    return client.post("/api/predict", json=payload)


# ---------- Home page ----------

def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"How strong is your password?" in response.data
    assert b'id="checkForm"' in response.data


def test_static_files_are_served(client):
    for path in ["/static/style.css", "/static/script.js", "/static/fonts/archivo-variable.woff2"]:
        response = client.get(path)
        assert response.status_code == 200, path
        response.close()


# ---------- Predictions ----------

@pytest.mark.parametrize("password, label, cls", [
    ("abc123", "Weak", 0),
    ("hello2026", "Medium", 1),
    ("correcthorsebattery", "Strong", 2),
])
def test_known_predictions(client, password, label, cls):
    response = predict(client, {"password": password})
    assert response.status_code == 200
    assert response.get_json() == {"strength": label, "class": cls}


def test_response_shape(client):
    data = predict(client, {"password": "Xy9@pL2#mQ8!"}).get_json()
    assert set(data) == {"strength", "class"}
    assert data["strength"] in {"Weak", "Medium", "Strong"}
    assert data["class"] in {0, 1, 2}


def test_exactly_256_characters_is_allowed(client):
    response = predict(client, {"password": "a" * 256})
    assert response.status_code == 200


# ---------- Validation ----------

@pytest.mark.parametrize("payload, message", [
    ({}, "Please provide a valid password."),
    ({"password": 12345}, "Please provide a valid password."),
    ({"password": None}, "Please provide a valid password."),
    ({"password": ""}, "Password cannot be empty."),
    ({"password": "    "}, "Password cannot be empty."),
    ({"password": "a" * 257}, "Password must not exceed 256 characters."),
])
def test_invalid_input(client, payload, message):
    response = predict(client, payload)
    assert response.status_code == 400
    assert response.get_json() == {"error": message}


def test_body_that_is_not_json(client):
    response = client.post("/api/predict", data="not json", content_type="text/plain")
    assert response.status_code == 400


# ---------- Feature extraction ----------

def test_feature_counts():
    row = extract_features("Ab1!xY").iloc[0].to_dict()
    assert row == {"length": 6, "uppercase": 2, "lowercase": 2, "special": 1, "numeric": 1}


def test_non_ascii_characters_count_as_special():
    # Same rule as the training data (regex [^A-Za-z0-9]).
    row = extract_features("é³").iloc[0].to_dict()
    assert row == {"length": 2, "uppercase": 0, "lowercase": 0, "special": 2, "numeric": 0}
