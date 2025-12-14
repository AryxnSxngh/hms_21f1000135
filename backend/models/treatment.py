from .database import db

class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key to the Appointment
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False, unique=True)

    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    notes = db.Column(db.Text)

    # --- Relationships ---
    appointment = db.relationship('Appointment', back_populates='treatment')