# app/utils/util.py
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import request, jsonify
from jose import jwt, JWTError

# In a real app this would live in an environment variable, never in code.
SECRET_KEY = "a-very-secret-key-for-the-mechanic-shop"
ALGORITHM = "HS256"


def encode_token(customer_id):
    """Create a JWT for a specific customer."""
    payload = {
        "exp": datetime.now(timezone.utc) + timedelta(days=1),  # expires in 1 day
        "iat": datetime.now(timezone.utc),                      # issued at
        "sub": str(customer_id),                                # who the token is for
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token


def token_required(f):
    """Decorator: requires a valid 'Bearer <token>' header.

    Passes the customer_id (from the token) as the first argument
    to the decorated view function.
    """

    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"message": "Token is missing. Use a Bearer token."}), 401

        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            customer_id = data["sub"]
        except JWTError:
            return jsonify({"message": "Invalid or expired token."}), 401

        return f(customer_id, *args, **kwargs)

    return decorated
