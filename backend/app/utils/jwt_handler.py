from app.core.security import create_access_token, decode_access_token


def generate_token(payload: dict):
    return create_access_token(payload)


def verify_token(token: str):
    return decode_access_token(token)