from functools import wraps
from flask import jsonify
from flask_login import current_user


def role_required(*roles):
    """Allow only the given roles (FR-AU-03)."""
    def wrapper(fn):
        @wraps(fn)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify(error="Login required"), 401
            if current_user.role not in roles:
                return jsonify(error="Access denied for your role"), 403
            return fn(*args, **kwargs)
        return decorated
    return wrapper