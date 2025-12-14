from flask import Blueprint, request, jsonify
from flask_security import auth_required, login_user, logout_user
from flask_security.utils import hash_password, verify_password
from models.database import db
from models.user import User, Role
from models.patient import Patient
import os

# Create a 'Blueprint' for all auth-related routes
auth_api = Blueprint('auth_api', __name__, url_prefix='/api')

# --- Patient Registration ---
# This is POST /api/register
@auth_api.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({"error": "Email already registered"}), 400
    
    try:
        # Create the new User
        new_user = User(
            email=data.get('email'),
            password=hash_password(data.get('password')),
            active=True,
            fs_uniquifier=f"user_{os.urandom(4).hex()}"
        )
        
        # Find the 'patient' role
        patient_role = Role.query.filter_by(name='patient').first()
        new_user.roles.append(patient_role)
        
        db.session.add(new_user)
        db.session.commit() # Commit to get the new_user.id
        
        # Create the associated Patient profile
        new_patient = Patient(
            user_id=new_user.id,
            name=data.get('name'),
            contact_info=data.get('contact_info')
        )
        db.session.add(new_patient)
        db.session.commit()
        
        return jsonify({"message": "Patient registered successfully"}), 201

    except Exception as e:
        db.session.rollback()
        print(f"An error occurred during registration: {e}")
        return jsonify({"error": "Registration failed", "details": str(e)}), 500

# --- User Login ---
# This is POST /api/login
@auth_api.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not verify_password(password, user.password):
        return jsonify({"error": "Invalid email or password"}), 401
    
    # login_user() from Flask-Security handles session/token
    login_user(user)
    
    # Get the auth token
    auth_token = user.get_auth_token()
    
    # Get the user's role
    role = user.roles[0].name if user.roles else 'unknown'
    
    return jsonify({
        "message": "Logged in successfully",
        "auth_token": auth_token,
        "role": role,
        "user_id": user.id
    }), 200

# --- User Logout ---
# This is POST /api/logout
@auth_api.route('/logout', methods=['POST'])
@auth_required('token') # Ensures the user is logged in
def logout():
    logout_user()
    return jsonify({"message": "Logged out successfully"}), 200