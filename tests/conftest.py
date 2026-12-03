import os
import sys
from pathlib import Path

# app.py loads "password_strength_model.pkl" with a relative path, so the
# tests have to run from the project folder. This makes `pytest` work no
# matter which directory it is started from.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)
