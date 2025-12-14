from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user
from models.database import db, cache
from models.department import Department
from models.doctor import Doctor
from models.availability import AvailabilitySlot
from models.appointment import Appointment
from models.patient import Patient
from datetime import datetime, timedelta
from tasks import export_patient_history 

patient_api = Blueprint('patient_api', __name__, url_prefix='/api/patient')

# --- 1. Get All Departments ---
@patient_api.route('/departments', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=60)
def get_departments():
    departments = Department.query.all()
    dept_list = [{"id": d.id, "name": d.name, "description": d.description} for d in departments]
    return jsonify(dept_list), 200

# --- 2. Get Doctors by Department ---
@patient_api.route('/departments/<int:dept_id>/doctors', methods=['GET'])
@auth_required('token')
@cache.cached(timeout=60, query_string=True)
def get_doctors_by_department(dept_id):
    doctors = Doctor.query.filter_by(department_id=dept_id, status='Active').all()
    doc_list = [{"id": d.id, "name": d.name} for d in doctors]
    return jsonify(doc_list), 200

# --- 3. Get Doctor Availability ---
@patient_api.route('/doctors/<int:doctor_id>/availability', methods=['GET'])
@auth_required('token')
def get_doctor_availability(doctor_id):
    slots = AvailabilitySlot.query.filter(
        AvailabilitySlot.doctor_id == doctor_id,
        AvailabilitySlot.status == 'Available',
        AvailabilitySlot.date >= datetime.now().date()
    ).order_by(AvailabilitySlot.date, AvailabilitySlot.start_time).all()
    
    slot_list = [{
        "slot_id": s.id, 
        "date": s.date.strftime('%Y-%m-%d'), 
        "start_time": s.start_time.strftime('%H:%M'),
        "end_time": s.end_time.strftime('%H:%M')
    } for s in slots]
    
    return jsonify(slot_list), 200

# --- 4. Book an Appointment ---
@patient_api.route('/appointments/book', methods=['POST'])
@auth_required('token')
def book_appointment():
    data = request.get_json()
    slot_id = data.get('slot_id')
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if not patient: return jsonify({"error": "Patient profile not found"}), 404
        
    slot = AvailabilitySlot.query.get(slot_id)
    if not slot or slot.status != 'Available': return jsonify({"error": "Slot not available"}), 400
        
    try:
        slot.status = 'Booked'
        new_appointment = Appointment(
            patient_id=patient.id,
            doctor_id=slot.doctor_id,
            slot_id=slot.id,
            date=slot.date,
            time=slot.start_time,
            status='Booked'
        )
        db.session.add(new_appointment)
        db.session.commit()
        return jsonify({"message": "Appointment booked successfully", "appointment_id": new_appointment.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Booking failed", "details": str(e)}), 500

# --- 5. View Appointments ---
@patient_api.route('/appointments', methods=['GET'])
@auth_required('token')
def get_my_appointments():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if not patient: return jsonify({"error": "Patient profile not found"}), 404
        
    appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date.desc()).all()
    app_list = []
    for app in appointments:
        app_data = {
            "id": app.id,
            "doctor_id": app.doctor_id, # Needed for reschedule logic
            "doctor_name": app.doctor.name,
            "department": app.doctor.department.name,
            "date": app.date.strftime('%Y-%m-%d'),
            "time": app.time.strftime('%H:%M'),
            "status": app.status,
            "treatment": None
        }
        if app.status == 'Completed' and app.treatment:
            app_data['treatment'] = {
                "diagnosis": app.treatment.diagnosis,
                "prescription": app.treatment.prescription,
                "notes": app.treatment.notes
            }
        app_list.append(app_data)
    return jsonify(app_list), 200

# --- 6. Cancel Appointment ---
@patient_api.route('/appointments/<int:app_id>/cancel', methods=['POST'])
@auth_required('token')
def cancel_appointment(app_id):
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if not patient: return jsonify({"error": "Patient profile not found"}), 404

    appointment = Appointment.query.get(app_id)
    if not appointment or appointment.patient_id != patient.id: return jsonify({"error": "Appointment not found"}), 404
    if appointment.status != 'Booked': return jsonify({"error": "Only booked appointments can be cancelled"}), 400

    app_datetime = datetime.combine(appointment.date, appointment.time)
    if app_datetime - datetime.now() < timedelta(hours=4):
        return jsonify({"error": "Cannot cancel within 4 hours of appointment time."}), 400

    try:
        appointment.status = 'Cancelled'
        if appointment.slot_id:
            slot = AvailabilitySlot.query.get(appointment.slot_id)
            if slot: slot.status = 'Available'
        db.session.commit()
        return jsonify({"message": "Appointment cancelled successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Cancellation failed", "details": str(e)}), 500

# --- 7. Export History ---
@patient_api.route('/export', methods=['POST'])
@auth_required('token')
def export_history():
    try:
        patient = Patient.query.filter_by(user_id=current_user.id).first()
        if not patient: return jsonify({"error": "Patient not found"}), 404
        export_patient_history.delay(patient.id, current_user.email)
        return jsonify({"message": "Export started! You will receive an email shortly."}), 200
    except Exception as e:
        print(f"Error in export_history: {e}")
        return jsonify({"error": "Failed to trigger export", "details": str(e)}), 500

# --- 8. Get/Update Profile (NEW) ---
@patient_api.route('/profile', methods=['GET', 'PUT'])
@auth_required('token')
def manage_profile():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    if not patient:
        return jsonify({"error": "Patient not found"}), 404
        
    if request.method == 'GET':
        return jsonify({
            "name": patient.name,
            "contact_info": patient.contact_info,
            "email": current_user.email
        }), 200
        
    if request.method == 'PUT':
        data = request.get_json()
        patient.name = data.get('name', patient.name)
        patient.contact_info = data.get('contact_info', patient.contact_info)
        db.session.commit()
        return jsonify({"message": "Profile updated successfully"}), 200