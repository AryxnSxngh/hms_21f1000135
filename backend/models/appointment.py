from .database import db

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)

    # We can also link the specific slot that was booked
    slot_id = db.Column(db.Integer, db.ForeignKey('availability_slot.id'), nullable=True) 

    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)

    # Status can be 'Booked', 'Completed', 'Cancelled'
    status = db.Column(db.String(20), nullable=False, default='Booked')

    # --- Relationships ---
    patient = db.relationship('Patient', back_populates='appointments')
    doctor = db.relationship('Doctor', back_populates='appointments')

    # Link to the Treatment
    treatment = db.relationship('Treatment', back_populates='appointment', uselist=False)