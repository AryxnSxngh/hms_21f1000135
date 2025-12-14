from flask import Blueprint, jsonify, request
from flask_security import auth_required, roles_required
from flask_security.utils import hash_password
from sqlalchemy import or_ # Import this for "OR" queries (Name OR Email)
from models.database import db
from models.user import User, Role
from models.doctor import Doctor
from models.patient import Patient
from models.department import Department
from models.appointment import Appointment
import os

# Create a 'Blueprint' for all admin-related routes
admin_api = Blueprint('admin_api', __name__, url_prefix='/api/admin')

# --- 1. Get Dashboard Statistics ---
@admin_api.route('/stats', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def get_stats():
    doctor_count = Doctor.query.count()
    patient_count = Patient.query.count()
    appointment_count = Appointment.query.count()
    
    return jsonify({
        "doctor_count": doctor_count,
        "patient_count": patient_count,
        "appointment_count": appointment_count
    }), 200

# --- 2. Add a New Department ---
@admin_api.route('/departments', methods=['POST'])
@auth_required('token')
@roles_required('admin')
def add_department():
    data = request.get_json()
    try:
        new_dept = Department(
            name=data.get('name'),
            description=data.get('description')
        )
        db.session.add(new_dept)
        db.session.commit()
        return jsonify({"message": "Department added successfully", "id": new_dept.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add department", "details": str(e)}), 500

# --- 3. Add a New Doctor ---
@admin_api.route('/doctors', methods=['POST'])
@auth_required('token')
@roles_required('admin')
def add_doctor():
    data = request.get_json()
    
    # Check if user (doctor) already exists
    if User.query.filter_by(email=data.get('email')).first():
        return jsonify({"error": "Email already registered for another user"}), 400
        
    try:
        # 1. Create the User login for the doctor
        new_user = User(
            email=data.get('email'),
            password=hash_password(data.get('password')),
            active=True,
            fs_uniquifier=f"doc_{os.urandom(4).hex()}"
        )
        doctor_role = Role.query.filter_by(name='doctor').first()
        new_user.roles.append(doctor_role)
        
        db.session.add(new_user)
        db.session.commit() # Commit to get the new_user.id

        # 2. Create the Doctor profile
        new_doctor = Doctor(
            user_id=new_user.id,
            name=data.get('name'),
            department_id=data.get('department_id'),
            status='Active' # Default status
        )
        db.session.add(new_doctor)
        db.session.commit()
        
        return jsonify({"message": "Doctor added successfully", "doctor_id": new_doctor.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add doctor", "details": str(e)}), 500

# --- 4a. Blacklist a Doctor ---
@admin_api.route('/doctors/<int:doctor_id>/blacklist', methods=['POST'])
@auth_required('token')
@roles_required('admin')
def blacklist_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({"error": "Doctor not found"}), 404
        
    try:
        doctor.status = 'Blacklisted'
        
        # Optional: Also deactivate the doctor's login
        if doctor.user:
            doctor.user.active = False
            
        db.session.commit()
        return jsonify({"message": f"Doctor {doctor.name} has been blacklisted"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update status", "details": str(e)}), 500

# --- 4b. Unblock a Doctor (NEW) ---
@admin_api.route('/doctors/<int:doctor_id>/unblock', methods=['POST'])
@auth_required('token')
@roles_required('admin')
def unblock_doctor(doctor_id):
    doctor = Doctor.query.get(doctor_id)
    if not doctor:
        return jsonify({"error": "Doctor not found"}), 404
        
    try:
        doctor.status = 'Active'
        
        # Reactivate the doctor's login
        if doctor.user:
            doctor.user.active = True
            
        db.session.commit()
        return jsonify({"message": f"Doctor {doctor.name} has been unblocked"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update status", "details": str(e)}), 500

# --- 5. Get All Doctors (Updated with Search) ---
@admin_api.route('/doctors', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def get_all_doctors():
    query = request.args.get('q') # Get the search term from URL
    
    if query:
        # Search by Name OR Email OR Department Name
        doctors = Doctor.query.join(User).join(Department).filter(
            or_(
                Doctor.name.ilike(f'%{query}%'),
                User.email.ilike(f'%{query}%'),
                Department.name.ilike(f'%{query}%')
            )
        ).all()
    else:
        doctors = Doctor.query.all()
        
    doc_list = [{
        "id": d.id,
        "name": d.name,
        "email": d.user.email,
        "department": d.department.name,
        "status": d.status
    } for d in doctors]
    return jsonify(doc_list), 200

# --- 6. Get All Patients (Updated with Search) ---
@admin_api.route('/patients', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def get_all_patients():
    query = request.args.get('q')
    
    if query:
        conditions = [
            Patient.name.ilike(f'%{query}%'),
            User.email.ilike(f'%{query}%')
        ]
        # Search by ID if it's a number
        if query.isdigit():
            conditions.append(Patient.id == int(query))
            
        patients = Patient.query.join(User).filter(or_(*conditions)).all()
    else:
        patients = Patient.query.all()
        
    pat_list = [{
        "id": p.id,
        "name": p.name,
        "email": p.user.email,
        "contact_info": p.contact_info
    } for p in patients]
    return jsonify(pat_list), 200

# --- 7. Get All Appointments (Searchable by Patient ID) ---
@admin_api.route('/appointments', methods=['GET'])
@auth_required('token')
@roles_required('admin')
def get_all_appointments():
    query = request.args.get('q')
    
    base_query = Appointment.query.join(Patient).join(Doctor).order_by(Appointment.date.desc())
    
    if query:
        conditions = [Patient.name.ilike(f'%{query}%')]
        # Search by Patient ID if numeric
        if query.isdigit():
            conditions.append(Patient.id == int(query))
            
        appointments = base_query.filter(or_(*conditions)).all()
    else:
        appointments = base_query.all()
        
    return jsonify([{
        "id": a.id,
        "date": a.date.strftime('%Y-%m-%d'),
        "time": a.time.strftime('%H:%M'),
        "patient_id": a.patient_id,
        "patient_name": a.patient.name,
        "doctor_name": a.doctor.name,
        "status": a.status
    } for a in appointments]), 200