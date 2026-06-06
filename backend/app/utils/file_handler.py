import os
import uuid


def ensure_directory(path: str):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def generate_unique_filename(filename: str):
    ext = ""
    if "." in filename:
        ext = "." + filename.split(".")[-1]
    return f"{uuid.uuid4().hex}{ext}"