from .database import db

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))
    # This 'doctors' field will let us see all doctors in this department
    doctors = db.relationship('Doctor', back_populates='department')