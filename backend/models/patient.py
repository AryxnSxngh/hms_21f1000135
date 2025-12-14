from .database import db

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    # Foreign Key to the User model (for login)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)

    # Patient-specific details
    name = db.Column(db.String(100), nullable=False)
    contact_info = db.Column(db.String(100))

    # --- Relationships ---
    # Link to the User model (one-to-one)
    user = db.relationship('User', backref=db.backref('patient', uselist=False))

    # Links to other tables
    appointments = db.relationship('Appointment', back_populates='patient', lazy='dynamic')