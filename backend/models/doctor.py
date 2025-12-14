from .database import db

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key to the User model (for login)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    # Foreign Key to the Department model
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'), nullable=False)

    # Doctor-specific details
    name = db.Column(db.String(100), nullable=False)

    # --- THIS IS THE NEW LINE ---
    status = db.Column(db.String(20), nullable=False, default='Active') # e.g., 'Active', 'Blacklisted'

    # --- Relationships ---
    # Link to the User model (one-to-one)
    user = db.relationship('User', backref=db.backref('doctor', uselist=False))
    # Link to the Department model (many-to-one)
    department = db.relationship('Department', back_populates='doctors')

    # Links to other tables
    availability_slots = db.relationship('AvailabilitySlot', back_populates='doctor', lazy='dynamic')
    appointments = db.relationship('Appointment', back_populates='doctor', lazy='dynamic')