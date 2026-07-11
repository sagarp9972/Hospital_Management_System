# Hospital Management System

A complete web-based Hospital Management System built with Flask and SQLite.
No MySQL required - works immediately!

## Features

- Role-based access: Admin, Doctor, Receptionist, Patient
- Patient registration and login
- Appointment booking system
- Doctor management
- Dashboard for each user role
- SQLite database (auto-created, no setup needed)

## Requirements

- Python 3.8 or higher
- Flask

## Installation

1. Extract this zip file

2. Open terminal/command prompt in the extracted folder

3. Install Flask:
```
pip install Flask
```

4. Run the application:
```
python app.py
```

5. Open your browser and go to:
```
http://localhost:5000
```

## Default Login Credentials

| Role         | Username      | Password    |
|--------------|---------------|-------------|
| Admin        | admin         | admin123    |
| Doctor       | dr_sharma     | doctor123   |
| Receptionist | recep_anjali  | recep123    |
| Patient      | patient_john  | patient123  |

## Project Structure

```
hospital_management_system/
├── app.py                     - Main Flask application
├── requirements.txt           - Python dependencies
├── hospital.db                - SQLite database (auto-created on first run)
├── static/
│   └── css/
│       └── style.css          - Custom stylesheet
└── templates/
    ├── index.html              - Homepage
    ├── login.html               - Login page
    ├── register.html            - Patient registration
    ├── admin/
    │   ├── dashboard.html
    │   ├── doctors.html
    │   ├── add_doctor.html
    │   └── patients.html
    ├── doctor/
    │   ├── dashboard.html
    │   └── appointments.html
    ├── receptionist/
    │   ├── dashboard.html
    │   └── book_appointment.html
    └── patient/
        ├── dashboard.html
        └── book_appointment.html
```

## Database Tables

1. Admin - Admin user accounts
2. Doctors - Doctor profiles and schedules
3. Receptionist - Receptionist accounts
4. Patients - Patient records
5. Appointments - Appointment bookings
6. Prescriptions - Medical prescriptions
7. Billing - Billing and payment records

## Resetting the Database

To start fresh, simply delete the `hospital.db` file and restart the application.
It will automatically recreate the database with sample data.

## Notes

- This project uses SQLite for simplicity - no external database server needed
- Passwords are stored in plain text for demonstration purposes only.
  For production use, implement password hashing (e.g., werkzeug.security)
- Debug mode is enabled by default for development

## Troubleshooting

**"No module named flask"**
```
pip install Flask
```

**Port 5000 already in use**

Edit the last line of app.py:
```python
app.run(debug=True, host='127.0.0.1', port=5001)
```

**Want a clean database?**

Delete hospital.db and run app.py again.
