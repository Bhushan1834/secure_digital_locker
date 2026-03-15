import os
from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import mysql.connector

# Initialize Flask App
app = Flask(__name__)
app.secret_key = 'super_secure_secret_key'  # Replace with a strong random key in production

# App Configurations
UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB upload limit
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'docx'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update your MySQL password here
    'database': 'digital_locker'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        # Security: Hash the password before storing
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        if conn is None:
            flash("Database connection failed. Is MySQL running?", "danger")
            return render_template('register.html')
            
        cursor = conn.cursor()
        
        try:
            # Query parameterization protects against SQL injection
            cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
                           (username, email, hashed_password))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash('Username or Email already exists.', 'danger')
        finally:
            cursor.close()
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        if conn is None:
            flash("Database connection failed.", "danger")
            return render_template('login.html')
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        # Verify user and password
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Logged in successfully.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please login to access the dashboard.', 'warning')
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "danger")
        return "Database Error", 500
        
    cursor = conn.cursor(dictionary=True)
    # Basic Access Control: Fetch only the current user's documents
    cursor.execute("SELECT * FROM documents WHERE user_id = %s ORDER BY upload_date DESC", (session['user_id'],))
    documents = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('dashboard.html', documents=documents, username=session['username'])

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if 'document' not in request.files:
        flash('No file part', 'danger')
        return redirect(url_for('dashboard'))
        
    file = request.files['document']
    if file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('dashboard'))
        
    if file and allowed_file(file.filename):
        # Security: Secure filename prevents path traversal
        original_filename = file.filename
        filename = secure_filename(file.filename)
        
        # Add a unique prefix to filename to avoid collisions
        unique_filename = f"{session['user_id']}_{os.urandom(8).hex()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO documents (user_id, filename, original_filename, file_path, file_size) VALUES (%s, %s, %s, %s, %s)",
                       (session['user_id'], unique_filename, original_filename, file_path, file_size))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Document successfully uploaded.', 'success')
    else:
        flash('File type not allowed. Allowed types: PDF, JPG, PNG, DOCX.', 'danger')
        
    return redirect(url_for('dashboard'))

@app.route('/download/<int:doc_id>')
def download_file(doc_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM documents WHERE id = %s AND user_id = %s", (doc_id, session['user_id']))
    document = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if document:
        return send_file(document['file_path'], as_attachment=True, download_name=document['original_filename'])
    else:
        flash('Document not found or access denied.', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/delete/<int:doc_id>', methods=['POST'])
def delete_file(doc_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM documents WHERE id = %s AND user_id = %s", (doc_id, session['user_id']))
    document = cursor.fetchone()
    
    if document:
        # Delete from filesystem
        if os.path.exists(document['file_path']):
            os.remove(document['file_path'])
            
        # Delete from database
        cursor.execute("DELETE FROM documents WHERE id = %s", (doc_id,))
        conn.commit()
        flash('Document deleted successfully.', 'success')
    else:
        flash('Document not found or access denied.', 'danger')
        
    cursor.close()
    conn.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Disable debug mode in production!
    app.run(debug=True, host='127.0.0.1', port=5000)
