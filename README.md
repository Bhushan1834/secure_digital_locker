# Secure Digital Locker Web Application

A professional, secure, and modern mini-project developed for a Cyber Security course. This web application allows users to register, securely log in, upload personal documents, manage them through a dashboard, download, and delete them safely.

## Project Features Checklist
- [x] **User Authentication:** Registration, secure login, logout
- [x] **Security:** Password hashing (Werkzeug), file size limit (5MB), allowed extensions validation (PDF, JPG, PNG, DOCX), SQL injection protection (Parameterized Queries), secure file names, basic access control.
- [x] **Document Management:** Upload, store securely, retain metadata, fetch from dashboard, download safely, delete securely.
- [x] **Database:** MySQL to track user credentials and document metadata.
- [x] **UI/UX:** Clean, modern, responsive glassmorphism UI built with HTML/CSS/JS.

---

## 🚀 Running Instructions Step-by-Step

### Prerequisites
Make sure you have the following installed on your machine:
- **Python 3.8+**
- **MySQL Server** (XAMPP, WAMP, or standalone MySQL workbench)
- **Git** (optional)

### Step 1: Clone or Set up the Project Folder
Ensure you are inside the `secure_digital_locker` working directory where all files (like `app.py`) are located.

### Step 2: Set up MySQL Database
1. Open your MySQL client (e.g., MySQL Workbench or phpMyAdmin if using XAMPP).
2. Copy the contents of the `database.sql` file.
3. Execute the SQL script. This will:
   - Create a database called `digital_locker`
   - Create the `users` and `documents` tables.

*Note:* In `app.py`, under Database Configuration, update the `password` to match your local MySQL root password if it is not empty.

```python
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '', # <--- CHANGE THIS IF NEEDED
    'database': 'digital_locker'
}
```

### Step 3: Install Dependencies
Open your command prompt or terminal inside the `secure_digital_locker` directory and run:

```bash
pip install -r requirements.txt
```
*(Optional but recommended: Create a virtual environment first: `python -m venv venv` and activate it)*

### Step 4: Run the Flask Server
Run the application using the following command:

```bash
python app.py
```

### Step 5: Access the Web Application
Open any modern web browser and go to:
**http://127.0.0.1:5000**

You will be greeted with the Login page. 
- Click on **Register** to create a new user.
- Log in and start uploading your personal documents securely!

---

## Structure Overview
```
secure_digital_locker/
│
├── app.py                 # Main Flask Application
├── requirements.txt       # Python dependencies
├── database.sql           # MySQL Table definitions
├── README.md              # Setup Instructions
├── uploads/               # Secure directory where files are stored
├── templates/             # HTML Jinja2 Templates
│   ├── base.html          # Base layout
│   ├── login.html         # Login Page
│   ├── register.html      # Registration Page
│   └── dashboard.html     # User Dashboard
└── static/                # Static assets
    ├── css/
    │   └── style.css      # Custom Modern CSS (Glassmorphism & Responsiveness)
    └── js/
        └── script.js      # Drag-and-drop & UI interactions
```
