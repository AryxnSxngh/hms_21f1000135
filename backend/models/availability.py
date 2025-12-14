from .database import db

class AvailabilitySlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key to the Doctor model
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)

    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    # Status can be 'Available' or 'Booked'
    status = db.Column(db.String(20), nullable=False, default='Available')

    # --- Relationships ---
    doctor = db.relationship('Doctor', back_populates='availability_slots')