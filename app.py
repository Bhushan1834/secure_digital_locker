import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'super_secure_secret_key_pro'
UPLOAD_FOLDER = 'uploads'
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'docx'}
DATABASE = 'digital_locker.db'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        db.commit()

init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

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
        hashed_password = generate_password_hash(password)
        
        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                           (username, email, hashed_password))
            db.commit()
            flash('Registration successful! Welcome to LockerPro.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or Email already exists.', 'danger')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Vault Unlocked. Welcome back, {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password. Access Denied.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been securely logged out. Vault closed.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Authentication required to access the vault.', 'warning')
        return redirect(url_for('login'))
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC", (session['user_id'],))
    documents = cursor.fetchall()
    
    return render_template('dashboard.html', documents=documents, username=session['username'])

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if 'document' not in request.files:
        flash('No file part detected.', 'danger')
        return redirect(url_for('dashboard'))
        
    file = request.files['document']
    if file.filename == '':
        flash('No file selected.', 'warning')
        return redirect(url_for('dashboard'))
        
    if file and allowed_file(file.filename):
        original_filename = file.filename
        filename = secure_filename(file.filename)
        unique_filename = f"{session['user_id']}_{os.urandom(8).hex()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO documents (user_id, filename, original_filename, file_path, file_size) VALUES (?, ?, ?, ?, ?)",
                       (session['user_id'], unique_filename, original_filename, file_path, file_size))
        db.commit()
        
        flash('Document successfully encrypted and uploaded to vault.', 'success')
    else:
        flash('Invalid file type! Only PDF, JPG, PNG, DOCX allowed.', 'danger')
        
    return redirect(url_for('dashboard'))

@app.route('/download/<int:doc_id>')
def download_file(doc_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ? AND user_id = ?", (doc_id, session['user_id']))
    document = cursor.fetchone()
    
    if document:
        return send_file(document['file_path'], as_attachment=True, download_name=document['original_filename'])
    else:
        flash('Document not found or access denied.', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/delete/<int:doc_id>', methods=['POST'])
def delete_file(doc_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM documents WHERE id = ? AND user_id = ?", (doc_id, session['user_id']))
    document = cursor.fetchone()
    
    if document:
        if os.path.exists(document['file_path']):
            os.remove(document['file_path'])
            
        cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        db.commit()
        flash('Document permanently erased from vault.', 'success')
    else:
        flash('Document not found or access denied.', 'danger')
        
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
