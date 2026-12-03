# Password Strength Predictor

A Flask web app that rates a password as **Weak**, **Medium** or **Strong** using a scikit-learn model trained on about 670,000 labelled passwords.

![Desktop](docs/screenshots/desktop_medium.png)

## Features

- **Key visual.** Every character typed cuts one notch into a brass key. Digits and symbols cut deeper than letters, so the shape of the key shows the make-up of the password at a glance.
- **"What the model sees" readout.** The five numbers the model actually receives (length, uppercase, lowercase, digits, symbols) update live. They are counted with the same ASCII rules as `extract_features()` in `app.py`.
- **Three-step scale** for Weak, Medium and Strong, because the model has three classes, not a score.
- **Result beside the form** on wide screens, below it on phones (the page scrolls to it).
- Error messages appear on the page, Enter key submits, and results fade when the password is edited so an old verdict is never mistaken for a new one.
- Keyboard focus is always visible, reduced-motion settings are respected and fonts are self-hosted so the app works offline.

| Desktop, before checking | Phone |
|---|---|
| ![Desktop, empty](docs/screenshots/desktop_empty.png) | ![Phone](docs/screenshots/mobile_strong.png) |

## Project structure

```
password-strength-predictor/
├── app.py                       Flask app and /api/predict endpoint
├── build_raw_dataset.py         public CSV  ->  "ML data.csv"
├── inspect_dataset.py           first look at the raw data
├── audit_features.py            compares stored vs recalculated features
├── check_conflicts.py           duplicate / conflicting label check
├── prepare_dataset.py           cleaning + feature extraction
├── train_model.py               trains 3 models, saves the best one
├── test_model.py                quick predictions from the command line
├── explain_model.py             what the saved model learned
├── password_strength_model.pkl  trained model used by app.py
├── requirements.txt
├── templates/index.html
├── static/
│   ├── style.css
│   ├── script.js
│   └── fonts/                   Archivo + IBM Plex Mono (SIL OFL)
├── tests/                       pytest suite
├── training_logs/               console output of every pipeline step
└── docs/screenshots/
```

## Running the app

Python 3.12 or newer is needed (the pinned NumPy 2.5 requires it). Tested on 3.13.

```bash
git clone <this repo>
cd password-strength-predictor
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. The trained model is already in the repo, so the app runs without the dataset.

Run the tests with `pytest`.

## Retraining the model

The dataset is not included in this repo because it is a list of real leaked passwords.

1. Download the *Password Strength Classifier Dataset* by bhavikbb from Kaggle (`data.csv`, about 670,000 rows). A copy also ships with [KalyanMurapaka45/Checking-Password-Strength-using-Machine-Learning](https://github.com/KalyanMurapaka45/Checking-Password-Strength-using-Machine-Learning) as `Password Strength.csv`.
2. Put it in `data_source/` and run:

```bash
python build_raw_dataset.py "data_source/Password Strength.csv"
python inspect_dataset.py
python audit_features.py
python check_conflicts.py
python prepare_dataset.py
python train_model.py
python test_model.py
python explain_model.py
```

The output of each step from the run that produced the committed model is in [`training_logs/`](training_logs).

## API

`POST /api/predict`

```json
{ "password": "hello2026" }
```

Response:

```json
{ "strength": "Medium", "class": 1 }
```

| Input | Status | Response |
|---|---|---|
| Valid password (1 to 256 characters) | 200 | `{"strength": "...", "class": 0/1/2}` |
| Missing / non-string `password`, or body is not JSON | 400 | `{"error": "Please provide a valid password."}` |
| Empty or only spaces | 400 | `{"error": "Password cannot be empty."}` |
| More than 256 characters | 400 | `{"error": "Password must not exceed 256 characters."}` |

## Results

| Model | Test accuracy |
|---|---|
| Decision Tree | 100.0 % |
| Random Forest | 100.0 % |
| Logistic Regression | 100.0 % |

All three tied, so `train_model.py` kept the first one, the Decision Tree.

The perfect score is not a sign of a great model. `explain_model.py` shows that in this dataset the label is decided by length alone: 1 to 7 characters is Weak, 8 to 13 is Medium, 14 or more is Strong. The model learned exactly that rule, which is why `Xy9@pL2#mQ8!` comes out as Medium. Treat the predictions as a demonstration of the ML pipeline, not as security advice.

## Known limitations

- Predictions depend only on length (see above).
- `test_model.py` counts characters with Python's `str.isupper()`, `str.isdigit()` and so on, while `app.py` and the training data use ASCII rules. For passwords with accented letters or symbols like `³` the two scripts compute different features.
- `app.py` runs Flask's development server with `debug=True`. Use a proper WSGI server for anything public.

## Credits

- Dataset: Password Strength Classifier Dataset (bhavikbb, Kaggle)
- Fonts: [Archivo](https://github.com/Omnibus-Type/Archivo) and [IBM Plex Mono](https://github.com/IBM/plex), both under the SIL Open Font License (license files in `static/fonts/`)
