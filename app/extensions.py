# app/extensions.py
from flask_marshmallow import Marshmallow
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache

ma = Marshmallow()

# Rate limiting (keyed by client IP). default_limits gives blanket
# protection to every route (optional challenge); individual routes can
# also set their own limit with @limiter.limit("...").
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

# Caching
cache = Cache()
