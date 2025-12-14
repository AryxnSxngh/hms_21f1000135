from app import create_app

# 1. Create the Flask application instance
flask_app = create_app()

# 2. Extract the Celery object that we attached to the app in app.py
# The worker will look for this 'celery_app' variable
celery_app = flask_app.extensions["celery"]
import tasks