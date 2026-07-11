"""
Hospital Management System - Complete Working Version
Uses SQLite - No MySQL Required!
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import datetime
import sqlite3
import os

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'hospital_secret_key_2024'

# Database file path
DATABASE = 'hospital.db'

# =====================================================
# DATABASE FUNCTIONS
# =====================================================

def get_db_connection():
    """Create database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database with all tables and sample data"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Drop existing tables if they exist
    cursor.execute('DROP TABLE IF EXISTS Billing')
    cursor.execute('DROP TABLE IF EXISTS Prescriptions')
    cursor.execute('DROP TABLE IF EXISTS Appointments')
    cursor.execute('DROP TABLE IF EXISTS Patients')
    cursor.execute('DROP TABLE IF EXISTS Receptionist')
    cursor.execute('DROP TABLE IF EXISTS Doctors')
    cursor.execute('DROP TABLE IF EXISTS Admin')
    
    # Create Admin table
    cursor.execute('''
        CREATE TABLE Admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Doctors table
    cursor.execute('''
        CREATE TABLE Doctors (
            doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            qualification TEXT,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            gender TEXT NOT NULL,
            consultation_fee REAL NOT NULL,
            available_days TEXT,
            available_time TEXT,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Receptionist table
    cursor.execute('''
        CREATE TABLE Receptionist (
            receptionist_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            gender TEXT,
            shift_timing TEXT,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Patients table
    cursor.execute('''
        CREATE TABLE Patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            date_of_birth DATE NOT NULL,
            age INTEGER,
            gender TEXT NOT NULL,
            blood_group TEXT,
            address TEXT,
            emergency_contact TEXT,
            medical_history TEXT,
            allergies TEXT,
            registered_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Active'
        )
    ''')
    
    # Create Appointments table
    cursor.execute('''
        CREATE TABLE Appointments (
            appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date DATE NOT NULL,
            appointment_time TIME NOT NULL,
            reason_for_visit TEXT,
            status TEXT DEFAULT 'Scheduled',
            symptoms TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
            FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id)
        )
    ''')
    
    # Create Prescriptions table
    cursor.execute('''
        CREATE TABLE Prescriptions (
            prescription_id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id INTEGER NOT NULL,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            diagnosis TEXT NOT NULL,
            medications TEXT NOT NULL,
            dosage_instructions TEXT,
            tests_recommended TEXT,
            next_visit_date DATE,
            additional_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (appointment_id) REFERENCES Appointments(appointment_id),
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
            FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id)
        )
    ''')
    
    # Create Billing table
    cursor.execute('''
        CREATE TABLE Billing (
            bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            appointment_id INTEGER,
            consultation_fee REAL DEFAULT 0.00,
            medicine_cost REAL DEFAULT 0.00,
            lab_charges REAL DEFAULT 0.00,
            room_charges REAL DEFAULT 0.00,
            other_charges REAL DEFAULT 0.00,
            total_amount REAL NOT NULL,
            discount REAL DEFAULT 0.00,
            final_amount REAL NOT NULL,
            payment_status TEXT DEFAULT 'Pending',
            payment_method TEXT,
            payment_date TIMESTAMP,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patients(patient_id),
            FOREIGN KEY (appointment_id) REFERENCES Appointments(appointment_id)
        )
    ''')
    
    # Insert sample data
    
    # Admin
    cursor.execute('''
        INSERT INTO Admin (username, password, full_name, email, phone)
        VALUES ('admin', 'admin123', 'System Administrator', 'admin@hospital.com', '9876543210')
    ''')
    
    # Doctors
    cursor.execute('''
        INSERT INTO Doctors (username, password, full_name, specialization, qualification, 
                           email, phone, gender, consultation_fee, available_days, available_time)
        VALUES ('dr_sharma', 'doctor123', 'Dr. Rajesh Sharma', 'Cardiology', 'MBBS, MD',
               'dr.sharma@hospital.com', '9876543211', 'Male', 800.00, 'Mon,Wed,Fri', '9:00 AM - 2:00 PM')
    ''')
    
    cursor.execute('''
        INSERT INTO Doctors (username, password, full_name, specialization, qualification, 
                           email, phone, gender, consultation_fee, available_days, available_time)
        VALUES ('dr_patel', 'doctor123', 'Dr. Priya Patel', 'Pediatrics', 'MBBS, MD',
               'dr.patel@hospital.com', '9876543212', 'Female', 600.00, 'Tue,Thu,Sat', '10:00 AM - 4:00 PM')
    ''')
    
    # Receptionist
    cursor.execute('''
        INSERT INTO Receptionist (username, password, full_name, email, phone, gender, shift_timing)
        VALUES ('recep_anjali', 'recep123', 'Anjali Verma', 'anjali@hospital.com', 
               '9876543215', 'Female', 'Morning')
    ''')
    
    # Patient
    cursor.execute('''
        INSERT INTO Patients (username, password, full_name, email, phone, date_of_birth, 
                            age, gender, blood_group, address)
        VALUES ('patient_john', 'patient123', 'John Doe', 'john@email.com', '9876543220',
               '1990-05-15', 34, 'Male', 'O+', '123 Main Street')
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully with sample data!")

# =====================================================
# DECORATORS
# =====================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_type' not in session or session['user_type'] != 'admin':
            flash('Admin access required!', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_type' not in session or session['user_type'] != 'doctor':
            flash('Doctor access required!', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def receptionist_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_type' not in session or session['user_type'] != 'receptionist':
            flash('Receptionist access required!', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# =====================================================
# ROUTES
# =====================================================

@app.route('/')
def index():
    """Homepage"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user_type = request.form.get('user_type')
        
        if not username or not password or not user_type:
            flash('Please fill all fields!', 'danger')
            return redirect(url_for('login'))
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Query based on user type
            if user_type == 'admin':
                cursor.execute("SELECT * FROM Admin WHERE username = ?", (username,))
                user = cursor.fetchone()
                id_field = 'admin_id'
            elif user_type == 'doctor':
                cursor.execute("SELECT * FROM Doctors WHERE username = ?", (username,))
                user = cursor.fetchone()
                id_field = 'doctor_id'
            elif user_type == 'receptionist':
                cursor.execute("SELECT * FROM Receptionist WHERE username = ?", (username,))
                user = cursor.fetchone()
                id_field = 'receptionist_id'
            elif user_type == 'patient':
                cursor.execute("SELECT * FROM Patients WHERE username = ?", (username,))
                user = cursor.fetchone()
                id_field = 'patient_id'
            else:
                flash('Invalid user type!', 'danger')
                conn.close()
                return redirect(url_for('login'))
            
            conn.close()
            
            # Verify password
            if user and user['password'] == password:
                session['user_id'] = user[id_field]
                session['username'] = user['username']
                session['full_name'] = user['full_name']
                session['user_type'] = user_type
                flash(f'Welcome {user["full_name"]}!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password!', 'danger')
                
        except Exception as e:
            flash(f'Login error: {str(e)}', 'danger')
            print(f"Login error: {e}")
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Patient registration"""
    if request.method == 'POST':
        try:
            # Get form data
            username = request.form.get('username')
            password = request.form.get('password')
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            dob = request.form.get('dob')
            gender = request.form.get('gender')
            blood_group = request.form.get('blood_group', '')
            address = request.form.get('address', '')
            
            # Validate required fields
            if not all([username, password, full_name, email, phone, dob, gender]):
                flash('Please fill all required fields!', 'danger')
                return redirect(url_for('register'))
            
            # Calculate age
            birth_date = datetime.strptime(dob, '%Y-%m-%d')
            today = datetime.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            
            # Database operations
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Check if username or email exists
            cursor.execute("SELECT * FROM Patients WHERE username = ? OR email = ?", (username, email))
            existing_user = cursor.fetchone()
            
            if existing_user:
                flash('Username or email already exists!', 'danger')
                conn.close()
                return redirect(url_for('register'))
            
            # Insert new patient
            cursor.execute('''
                INSERT INTO Patients (username, password, full_name, email, phone, 
                                    date_of_birth, age, gender, blood_group, address)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, password, full_name, email, phone, dob, age, gender, blood_group, address))
            
            conn.commit()
            conn.close()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            flash(f'Registration error: {str(e)}', 'danger')
            print(f"Registration error: {e}")
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard router"""
    user_type = session.get('user_type')
    
    if user_type == 'admin':
        return redirect(url_for('admin_dashboard'))
    elif user_type == 'doctor':
        return redirect(url_for('doctor_dashboard'))
    elif user_type == 'receptionist':
        return redirect(url_for('receptionist_dashboard'))
    elif user_type == 'patient':
        return redirect(url_for('patient_dashboard'))
    else:
        flash('Invalid user type!', 'danger')
        return redirect(url_for('logout'))

# =====================================================
# ADMIN ROUTES
# =====================================================

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as count FROM Doctors WHERE status = 'Active'")
        total_doctors = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Patients WHERE status = 'Active'")
        total_patients = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Appointments WHERE status = 'Scheduled'")
        pending_appointments = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Billing WHERE payment_status = 'Pending'")
        pending_payments = cursor.fetchone()['count']
        
        conn.close()
        
        return render_template('admin/dashboard.html',
                             total_doctors=total_doctors,
                             total_patients=total_patients,
                             pending_appointments=pending_appointments,
                             pending_payments=pending_payments)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('index'))

@app.route('/admin/doctors')
@login_required
@admin_required
def admin_doctors():
    """View all doctors"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Doctors ORDER BY created_at DESC")
        doctors = cursor.fetchall()
        conn.close()
        return render_template('admin/doctors.html', doctors=doctors)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/add_doctor', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    """Add new doctor"""
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            password = request.form.get('password')
            full_name = request.form.get('full_name')
            specialization = request.form.get('specialization')
            qualification = request.form.get('qualification')
            email = request.form.get('email')
            phone = request.form.get('phone')
            gender = request.form.get('gender')
            consultation_fee = request.form.get('consultation_fee')
            available_days = request.form.get('available_days')
            available_time = request.form.get('available_time')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM Doctors WHERE username = ? OR email = ?", (username, email))
            if cursor.fetchone():
                flash('Username or email already exists!', 'danger')
                conn.close()
                return redirect(url_for('add_doctor'))
            
            cursor.execute('''
                INSERT INTO Doctors (username, password, full_name, specialization, qualification,
                                   email, phone, gender, consultation_fee, available_days, available_time)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (username, password, full_name, specialization, qualification, email, phone,
                  gender, consultation_fee, available_days, available_time))
            
            conn.commit()
            conn.close()
            
            flash('Doctor added successfully!', 'success')
            return redirect(url_for('admin_doctors'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('add_doctor'))
    
    return render_template('admin/add_doctor.html')

@app.route('/admin/patients')
@login_required
@admin_required
def admin_patients():
    """View all patients"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Patients ORDER BY registered_date DESC")
        patients = cursor.fetchall()
        conn.close()
        return render_template('admin/patients.html', patients=patients)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('admin_dashboard'))

# =====================================================
# DOCTOR ROUTES
# =====================================================

@app.route('/doctor/dashboard')
@login_required
@doctor_required
def doctor_dashboard():
    """Doctor dashboard"""
    try:
        doctor_id = session.get('user_id')
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, p.full_name as patient_name, p.phone, p.age, p.gender
            FROM Appointments a
            JOIN Patients p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = ? AND a.appointment_date = date('now')
            ORDER BY a.appointment_time
        ''', (doctor_id,))
        todays_appointments = cursor.fetchall()
        
        cursor.execute('''
            SELECT COUNT(*) as count FROM Appointments
            WHERE doctor_id = ? AND appointment_date > date('now')
        ''', (doctor_id,))
        upcoming_count = cursor.fetchone()['count']
        
        conn.close()
        return render_template('doctor/dashboard.html',
                             todays_appointments=todays_appointments,
                             upcoming_count=upcoming_count)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('doctor/dashboard.html', todays_appointments=[], upcoming_count=0)

@app.route('/doctor/appointments')
@login_required
@doctor_required
def doctor_appointments():
    """View doctor's appointments"""
    try:
        doctor_id = session.get('user_id')
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, p.full_name as patient_name, p.phone, p.age, p.gender, p.blood_group
            FROM Appointments a
            JOIN Patients p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = ?
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
        ''', (doctor_id,))
        appointments = cursor.fetchall()
        conn.close()
        
        return render_template('doctor/appointments.html', appointments=appointments)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('doctor_dashboard'))

# =====================================================
# RECEPTIONIST ROUTES
# =====================================================

@app.route('/receptionist/dashboard')
@login_required
@receptionist_required
def receptionist_dashboard():
    """Receptionist dashboard"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, p.full_name as patient_name, d.full_name as doctor_name
            FROM Appointments a
            JOIN Patients p ON a.patient_id = p.patient_id
            JOIN Doctors d ON a.doctor_id = d.doctor_id
            WHERE a.appointment_date = date('now')
            ORDER BY a.appointment_time
        ''')
        todays_appointments = cursor.fetchall()
        
        cursor.execute('''
            SELECT b.*, p.full_name as patient_name
            FROM Billing b
            JOIN Patients p ON b.patient_id = p.patient_id
            WHERE b.payment_status = 'Pending'
            ORDER BY b.created_at DESC
            LIMIT 10
        ''')
        pending_bills = cursor.fetchall()
        
        conn.close()
        return render_template('receptionist/dashboard.html',
                             todays_appointments=todays_appointments,
                             pending_bills=pending_bills)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('receptionist/dashboard.html', todays_appointments=[], pending_bills=[])

@app.route('/receptionist/book_appointment', methods=['GET', 'POST'])
@login_required
@receptionist_required
def book_appointment():
    """Book new appointment"""
    if request.method == 'POST':
        try:
            patient_id = request.form.get('patient_id')
            doctor_id = request.form.get('doctor_id')
            appointment_date = request.form.get('appointment_date')
            appointment_time = request.form.get('appointment_time')
            reason = request.form.get('reason')
            symptoms = request.form.get('symptoms', '')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO Appointments (patient_id, doctor_id, appointment_date, 
                                        appointment_time, reason_for_visit, symptoms, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (patient_id, doctor_id, appointment_date, appointment_time, reason, 
                  symptoms, session.get('username')))
            conn.commit()
            conn.close()
            
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('receptionist_dashboard'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('book_appointment'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT patient_id, full_name, phone FROM Patients WHERE status = 'Active'")
    patients = cursor.fetchall()
    cursor.execute("SELECT doctor_id, full_name, specialization FROM Doctors WHERE status = 'Active'")
    doctors = cursor.fetchall()
    conn.close()
    
    return render_template('receptionist/book_appointment.html', patients=patients, doctors=doctors)

# =====================================================
# PATIENT ROUTES
# =====================================================

@app.route('/patient/dashboard')
@login_required
def patient_dashboard():
    """Patient dashboard"""
    try:
        patient_id = session.get('user_id')
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, d.full_name as doctor_name, d.specialization
            FROM Appointments a
            JOIN Doctors d ON a.doctor_id = d.doctor_id
            WHERE a.patient_id = ? AND a.appointment_date >= date('now')
            ORDER BY a.appointment_date, a.appointment_time
        ''', (patient_id,))
        upcoming_appointments = cursor.fetchall()
        
        cursor.execute('''
            SELECT pr.*, d.full_name as doctor_name, a.appointment_date
            FROM Prescriptions pr
            JOIN Doctors d ON pr.doctor_id = d.doctor_id
            JOIN Appointments a ON pr.appointment_id = a.appointment_id
            WHERE pr.patient_id = ?
            ORDER BY pr.created_at DESC
            LIMIT 5
        ''', (patient_id,))
        recent_prescriptions = cursor.fetchall()
        
        conn.close()
        return render_template('patient/dashboard.html',
                             upcoming_appointments=upcoming_appointments,
                             recent_prescriptions=recent_prescriptions)
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return render_template('patient/dashboard.html', upcoming_appointments=[], recent_prescriptions=[])

@app.route('/patient/book_appointment', methods=['GET', 'POST'])
@login_required
def patient_book_appointment():
    """Patient books own appointment"""
    if request.method == 'POST':
        try:
            doctor_id = request.form.get('doctor_id')
            appointment_date = request.form.get('appointment_date')
            appointment_time = request.form.get('appointment_time')
            reason = request.form.get('reason')
            symptoms = request.form.get('symptoms', '')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO Appointments (patient_id, doctor_id, appointment_date,
                                        appointment_time, reason_for_visit, symptoms, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (session.get('user_id'), doctor_id, appointment_date, appointment_time,
                  reason, symptoms, session.get('username')))
            conn.commit()
            conn.close()
            
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('patient_dashboard'))
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('patient_book_appointment'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT doctor_id, full_name, specialization, consultation_fee, 
               available_days, available_time
        FROM Doctors WHERE status = 'Active'
    ''')
    doctors = cursor.fetchall()
    conn.close()
    
    return render_template('patient/book_appointment.html', doctors=doctors)

# =====================================================
# ERROR HANDLERS
# =====================================================

@app.errorhandler(404)
def not_found(e):
    return "<h1>404 - Page Not Found</h1><a href='/'>Go Home</a>", 404

@app.errorhandler(500)
def server_error(e):
    return "<h1>500 - Server Error</h1><a href='/'>Go Home</a>", 500

# =====================================================
# MAIN
# =====================================================

if __name__ == '__main__':
    # Initialize database if it doesn't exist
    if not os.path.exists(DATABASE):
        print("Creating new database...")
        init_database()
    else:
        print("Database exists")
    
    print("\n" + "="*60)
    print("HOSPITAL MANAGEMENT SYSTEM - SQLite Version")
    print("="*60)
    print(f"\nDatabase: {DATABASE}")
    print("Server: http://localhost:5000")
    print("\nDefault Logins:")
    print("   Admin:        admin / admin123")
    print("   Doctor:       dr_sharma / doctor123")
    print("   Receptionist: recep_anjali / recep123")
    print("   Patient:      patient_john / patient123")
    print("\nPress CTRL+C to quit")
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)
