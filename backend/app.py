import os
from flask import Flask
from flask_cors import CORS
from flask_security import Security, SQLAlchemyUserDatastore
from flask_security.utils import hash_password
from celery_worker import celery_init_app
from flask_mail import Mail # <--- IMPORT FLASK-MAIL

# --- Import Models ---
from models.database import db, cache
from models.user import User, Role
from models.department import Department
from models.doctor import Doctor
from models.patient import Patient
from models.availability import AvailabilitySlot
from models.appointment import Appointment
from models.treatment import Treatment
from routes.auth import auth_api
from routes.patient import patient_api
from routes.doctor import doctor_api
from routes.admin import admin_api

def create_app():
    app = Flask(__name__)

    # --- App Configuration ---
    app.config['SECRET_KEY'] = 'a-very-secret-key-that-you-should-change'
    
    db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'hms.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['SECURITY_PASSWORD_SALT'] = 'a-very-secure-salt-you-should-change'
    app.config['SECURITY_REGISTERABLE'] = True
    app.config['SECURITY_SEND_REGISTER_EMAIL'] = False
    app.config['SECURITY_UNAUTHORIZED_VIEW'] = None
    app.config['SECURITY_TOKEN_AUTHENTICATION_HEADER'] = "Authentication-Token"

    # --- EMAIL CONFIGURATION (GMAIL) ---
    # YOU MUST REPLACE THESE WITH YOUR REAL CREDENTIALS
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = 'arynsng17@gmail.com' 
    app.config['MAIL_PASSWORD'] = 'wrsr tjua muay ltgj'     
    app.config['MAIL_DEFAULT_SENDER'] = 'arynsng17@gmail.com' 
    
    # Initialize Mail
    mail = Mail(app)
    # -----------------------------------

    # --- CACHE CONFIGURATION ---
    app.config['CACHE_TYPE'] = 'RedisCache'
    app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/1'
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300

    # --- CELERY CONFIGURATION WITH SCHEDULE ---
    app.config.from_mapping(
        CELERY=dict(
            broker_url="redis://localhost:6379/0",
            result_backend="redis://localhost:6379/0",
            task_ignore_result=True,
            beat_schedule={
                'daily-reminders': {
                    'task': 'tasks.send_daily_reminders',
                    'schedule': 30.0, # Runs every 30 seconds (for testing)
                },
                'monthly-report': {
                    'task': 'tasks.send_monthly_report',
                    'schedule': 60.0, # Runs every 60 seconds (for testing)
                }
            }
        ),
    )
    # Initialize Celery using the helper function
    app.extensions["celery"] = celery_init_app(app)
    # --- END CELERY CONFIGURATION ---

    # --- Initialize Extensions ---
    db.init_app(app)
    cache.init_app(app)
    
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security = Security(app, user_datastore)

    # --- Database Creation ---
    if not os.path.exists(db_path):
        with app.app_context():
            db.create_all()
            print("Database created.")
            
            # Create Roles
            user_datastore.find_or_create_role(name='admin', description='Administrator')
            user_datastore.find_or_create_role(name='doctor', description='Doctor')
            user_datastore.find_or_create_role(name='patient', description='Patient')
            
            # Create Admin User
            hashed_pass = hash_password("admin123")
            user_datastore.create_user(
                email="admin@hospital.com", 
                password=hashed_pass,
                fs_uniquifier=f"admin_{os.urandom(4).hex()}",
                roles=['admin']
            )
            
            db.session.commit()
            print("Admin user created.")

    @app.route('/')
    def hello():
        return "Hello from the HMS Backend!"
        
    # Register Routes
    app.register_blueprint(auth_api)
    app.register_blueprint(patient_api)
    app.register_blueprint(doctor_api)
    app.register_blueprint(admin_api)

    # CORS
    CORS(app, supports_credentials=True, resources={r"/*": {"origins": "*"}})

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)