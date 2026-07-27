import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE = os.path.join(BASE_DIR, "attendance.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

FACE_FOLDER = os.path.join(BASE_DIR, "static", "faces")

ENCODING_FOLDER = os.path.join(BASE_DIR, "static", "encodings")

SECRET_KEY = "secret key"

EMAIL_ADDRESS = "your email"
EMAIL_PASSWORD = "your password"