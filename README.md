Hospital Management System (HMS)

A full-stack web application for managing hospital operations, including patient appointments, doctor availability, and administrative tasks.

🛠️ Tech Stack

Backend: Flask (Python), SQLite

Frontend: Vue.js 3, Bootstrap 5

Database: SQLite (SQLAlchemy ORM)

Async Jobs: Celery, Redis

Caching: Flask-Caching (Redis)

📂 Project Structure

/hms_project
├── backend/            # Flask API & Celery Worker
│   ├── models/         # Database Models
│   ├── routes/         # API Endpoints
│   ├── app.py          # App Entry Point
│   ├── tasks.py        # Celery Tasks (Email, Export)
│   └── ...
└── frontend/           # Vue.js UI
    ├── src/
    │   ├── views/      # Page Components
    │   └── ...


🚀 How to Run the Application

This application requires three separate terminals running simultaneously.

Prerequisite: Configuration

Before running, open backend/app.py and backend/tasks.py. Ensure you have updated the Email Configuration and Google Chat Webhook URL with your own credentials if you want real emails/alerts to work.

Terminal 1: The Backend (Flask API)

Run this in your main Windows/OS terminal.

Navigate to the backend folder:

cd backend


Activate the virtual environment:

venv\Scripts\activate


Install dependencies (if not already installed):

pip install -r requirements.txt
# OR manually: pip install Flask Flask-SQLAlchemy Flask-Security-Too Flask-CORS Flask-Mail Flask-Caching celery redis argon2-cffi


Start the Server:

python app.py


The API will run at http://127.0.0.1:5000.

Terminal 2: The Frontend (Vue.js)

Run this in a second Windows/OS terminal.

Navigate to the frontend folder:

cd frontend


Install dependencies (first time only):

npm install


Start the Development Server:

npm run dev


The UI will run at http://localhost:5173.

Terminal 3: Background Worker (Celery & Redis)

Run this in your WSL (Ubuntu) terminal.

Start the Redis Server:

sudo service redis-server start


Navigate to the project folder (adjust path as needed):

cd /mnt/d/hms_21f1000135/backend


Activate the Linux virtual environment:

source venv_linux/bin/activate


Start the Celery Worker + Scheduler:

./venv_linux/bin/celery -A make_celery worker --loglevel=info -B


🔑 Default Credentials

The database is pre-seeded with an Admin user:

Role: Admin

Email: admin@hospital.com

Password: admin123

You can create Doctors and Departments by logging in as the Admin.
Patients can self-register via the "Register" link on the login page.

✨ Key Features

Role-Based Access Control: Distinct dashboards for Admins, Doctors, and Patients.

Appointment Booking: Patients can browse departments and book available slots.

Availability Management: Doctors set their own schedules.

Cancellation Logic: Patients can cancel appointments (up to 4 hours prior).

Search: Admins can search for doctors and patients; Patients can filter doctors.

Async Exports: Patients can export their treatment history to CSV (emailed via Celery).

Daily Reminders: Scheduled jobs send alerts for today's appointments.