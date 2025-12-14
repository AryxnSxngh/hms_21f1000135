from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache

# Initialize the database instance
db = SQLAlchemy()

# Initialize the cache instance
cache = Cache()