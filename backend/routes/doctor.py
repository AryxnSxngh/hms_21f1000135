from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user
from models.database import db
from models.doctor import Doctor
from models.patient import Patient
from models.availability import AvailabilitySlot
from models.appointment import Appointment
from models.treatment import Treatment
from datetime import datetime

# Create a 'Blueprint' for all doctor-related routes
doctor_api = Blueprint('doctor_api', __name__, url_prefix='/api/doctor')

# --- 1. Get Doctor's Upcoming Appointments ---
@doctor_api.route('/appointments', methods=['GET'])
@auth_required('token')
def get_doctor_appointments():
    # Find the doctor profile of the currently logged-in user
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({"error": "Doctor profile not found"}), 404
        
    # Get all appointments for this doctor that are 'Booked'
    appointments = Appointment.query.filter_by(
        doctor_id=doctor.id,
        status='Booked'
    ).order_by(Appointment.date, Appointment.time).all()
    
    app_list = []
    for app in appointments:
        app_list.append({
            "id": app.id,
            "patient_id": app.patient_id,  # Critical for view history
            "patient_name": app.patient.name,
            "date": app.date.strftime('%Y-%m-%d'),
            "time": app.time.strftime('%H:%M'),
            "status": app.status
        })
        
    return jsonify(app_list), 200

# --- 2. Complete an Appointment & Add Treatment ---
@doctor_api.route('/appointments/<int:app_id>/complete', methods=['POST'])
@auth_required('token')
def complete_appointment(app_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({"error": "Doctor profile not found"}), 404
        
    # Find the appointment
    appointment = Appointment.query.get(app_id)
    
    # Security check: Make sure this appointment belongs to this doctor
    if not appointment or appointment.doctor_id != doctor.id:
        return jsonify({"error": "Appointment not found or not assigned to this doctor"}), 404
        
    # Get treatment data from the request
    data = request.get_json()
    diagnosis = data.get('diagnosis')
    prescription = data.get('prescription')
    notes = data.get('notes')
    
    if not diagnosis:
        return jsonify({"error": "Diagnosis is required"}), 400
        
    try:
        # 1. Update the appointment status
        appointment.status = 'Completed'
        
        # 2. Create the new treatment record
        new_treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes
        )
        db.session.add(new_treatment)
        db.session.commit()
        
        return jsonify({"message": "Appointment completed and treatment recorded"}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to complete appointment", "details": str(e)}), 500

# --- 3. Add Availability Slots ---
@doctor_api.route('/availability', methods=['POST'])
@auth_required('token')
def add_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({"error": "Doctor profile not found"}), 404
        
    data = request.get_json()
    date_str = data.get('date') # e.g., "2025-11-20"
    start_str = data.get('start_time') # e.g., "09:00"
    end_str = data.get('end_time') # e.g., "09:30"

    try:
        new_slot = AvailabilitySlot(
            doctor_id=doctor.id,
            date=datetime.strptime(date_str, '%Y-%m-%d').date(),
            start_time=datetime.strptime(start_str, '%H:%M').time(),
            end_time=datetime.strptime(end_str, '%H:%M').time(),
            status='Available'
        )
        db.session.add(new_slot)
        db.session.commit()
        
        return jsonify({"message": "Availability slot added successfully", "slot_id": new_slot.id}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to add slot", "details": str(e)}), 500

# --- 4. Get a Specific Patient's History ---
@doctor_api.route('/patients/<int:patient_id>/history', methods=['GET'])
@auth_required('token')
def get_patient_history(patient_id):
    # Get all COMPLETED appointments for this patient
    appointments = Appointment.query.filter_by(
        patient_id=patient_id,
        status='Completed'
    ).order_by(Appointment.date.desc()).all()
    
    history_list = []
    for app in appointments:
        if app.treatment:
            history_list.append({
                "appointment_id": app.id,
                "date": app.date.strftime('%Y-%m-%d'),
                "doctor_name": app.doctor.name,
                "diagnosis": app.treatment.diagnosis,
                "prescription": app.treatment.prescription,
                "notes": app.treatment.notes
            })
            
    return jsonify(history_list), 200

# --- 5. Cancel Appointment (NEW) ---
@doctor_api.route('/appointments/<int:app_id>/cancel', methods=['POST'])
@auth_required('token')
def cancel_appointment(app_id):
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if not doctor:
        return jsonify({"error": "Doctor profile not found"}), 404

    appointment = Appointment.query.get(app_id)
    
    # Security Check
    if not appointment or appointment.doctor_id != doctor.id:
        return jsonify({"error": "Appointment not found or not assigned to you"}), 404

    try:
        # 1. Update status to Cancelled
        appointment.status = 'Cancelled'
        
        # 2. Release the slot back to Available
        if appointment.slot_id:
            slot = AvailabilitySlot.query.get(appointment.slot_id)
            if slot:
                slot.status = 'Available'
                
        db.session.commit()
        return jsonify({"message": "Appointment cancelled successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to cancel appointment", "details": str(e)}), 500