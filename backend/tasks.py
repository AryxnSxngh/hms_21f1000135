from celery import shared_task
from flask import current_app
from flask_mail import Message
from models.patient import Patient
from models.doctor import Doctor
from models.appointment import Appointment
import csv
import io
import time
from datetime import datetime
import requests

# --- Job 1: Export Patient History (Real Email with CSV Attachment) ---
@shared_task(ignore_result=False)
def export_patient_history(patient_id, email):
    print(f"Starting CSV export for Patient ID: {patient_id}")
    
    patient = Patient.query.get(patient_id)
    if not patient:
        return "Patient not found"

    # 1. Fetch Data
    appointments = Appointment.query.filter_by(
        patient_id=patient_id, 
        status='Completed'
    ).all()

    # 2. Generate CSV in Memory
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Doctor', 'Department', 'Diagnosis', 'Prescription', 'Notes'])
    
    for app in appointments:
        if app.treatment:
            writer.writerow([
                app.date, 
                app.doctor.name, 
                app.doctor.department.name,
                app.treatment.diagnosis,
                app.treatment.prescription,
                app.treatment.notes
            ])
            
    # Convert string content to bytes for attachment
    csv_content = output.getvalue()
    csv_bytes = csv_content.encode('utf-8')
    
    # 3. Send Real Email
    try:
        mail = current_app.extensions['mail']
        msg = Message(
            subject="Your Patient History Export",
            recipients=[email],
            body="Hello,\n\nPlease find attached your treatment history CSV file.\n\nRegards,\nHMS Team",
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        # Attach the CSV 
        msg.attach(
            filename="patient_history.csv",
            content_type="text/csv",
            data=csv_bytes
        )
        
        mail.send(msg)
        print(f"✅ EMAIL SENT TO: {email}")
        return "Export emailed successfully."
        
    except Exception as e:
        print(f"❌ EMAIL FAILED: {str(e)}")
        return f"Email failed: {str(e)}"

# --- Job 2: Daily Reminders (Google Chat / Simulation) ---
@shared_task(ignore_result=False)
def send_daily_reminders():
    print("--- 🔔 STARTING DAILY REMINDERS JOB ---")
    
    today = datetime.now().date()
    appointments = Appointment.query.filter_by(date=today, status='Booked').all()
    
    if not appointments:
        return "No reminders needed."

    # PASTE YOUR WEBHOOK URL HERE
    webhook_url = "https://chat.googleapis.com/v1/spaces/AAQAXqmUd74/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=mb5qB4kbrCF17cwjn2EpWR5g04_3JeCWRmrDdZfCi5A" 

    for app in appointments:
        message_text = f"🚨 *Daily Reminder*\nHello {app.patient.name}, you have an appointment with *Dr. {app.doctor.name}* today at *{app.time}*."
        
        try:
            if "http" in webhook_url:
                requests.post(webhook_url, json={"text": message_text})
                print(f"✅ Google Chat Alert Sent for {app.patient.name}")
            else:
                print(f"🚀 [MOCK ALERT] {message_text}")
        except Exception as e:
            print(f"❌ Alert Failed: {e}")
    
    return f"Sent {len(appointments)} reminders."

# --- Job 3: Monthly Activity Report (Real Email) ---
@shared_task(ignore_result=False)
def send_monthly_report():
    print("--- 📊 GENERATING MONTHLY DOCTOR REPORTS ---")
    
    doctors = Doctor.query.all()
    mail = current_app.extensions['mail']
    
    for doc in doctors:
        # Get completed appointments
        completed_apps = Appointment.query.filter_by(
            doctor_id=doc.id, 
            status='Completed'
        ).all()
        
        # Build HTML Table
        rows = ""
        for app in completed_apps:
            diagnosis = app.treatment.diagnosis if app.treatment else "N/A"
            rows += f"""
            <tr>
                <td style="padding:8px; border:1px solid #ddd;">{app.date}</td>
                <td style="padding:8px; border:1px solid #ddd;">{app.patient.name}</td>
                <td style="padding:8px; border:1px solid #ddd;">{diagnosis}</td>
            </tr>
            """
        
        html_report = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #2c3e50;">Monthly Activity Report</h2>
                <p><strong>Doctor:</strong> Dr. {doc.name}</p>
                <p><strong>Total Patients Treated:</strong> {len(completed_apps)}</p>
                <table style="width: 100%; border-collapse: collapse;">
                    <thead>
                        <tr style="background-color: #f2f2f2;">
                            <th style="padding:8px; border:1px solid #ddd;">Date</th>
                            <th style="padding:8px; border:1px solid #ddd;">Patient</th>
                            <th style="padding:8px; border:1px solid #ddd;">Diagnosis</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </body>
        </html>
        """
        
        # Send Real Email
        try:
            msg = Message(
                subject=f"Monthly Report - {datetime.now().strftime('%B %Y')}",
                recipients=[doc.user.email],
                html=html_report,
                sender=current_app.config['MAIL_DEFAULT_SENDER']
            )
            mail.send(msg)
            print(f"✅ REPORT EMAILED TO: {doc.user.email}")
        except Exception as e:
            print(f"❌ REPORT FAILED for {doc.user.email}: {e}")
        
    return "Reports generated."