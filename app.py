from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import numpy as np
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)  
app.secret_key = 'supersecret'

# 🔹 Load models once to avoid reloading on each prediction
models = {
    'aman': joblib.load('models/aman_model.pkl'),
    'anupam': joblib.load('models/anupam_model.pkl'),
    'ashneer': joblib.load('models/ashneer_model.pkl'),
    'ghazal': joblib.load('models/ghazal_model.pkl'),
    'namita': joblib.load('models/namita_model.pkl'),
    'peyush': joblib.load('models/peyush_model.pkl'),
    'vineeta': joblib.load('models/vineeta_model.pkl'),
}

# 🔹 Upload config
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 🔹 Database connection helper
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

# 🔹 Routes
@app.route('/')
def index():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        form_type = request.form.get('form_type')
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()

        if form_type == 'login':
            cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
            user = cursor.fetchone()
            conn.close()
            if user:
                session['user'] = username
                return redirect('/home')
            else:
                error = "Invalid username or password."
        elif form_type == 'signup':
            try:
                cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
                conn.commit()
                conn.close()
                return redirect('/login')
            except sqlite3.IntegrityError:
                error = "Username already exists. Try a different one."
    return render_template('login.html', error=error)

@app.route('/signup')
def signup():
    return redirect('/login')

@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/login')
    return render_template('home.html', user=session['user'])

@app.route('/predict', methods=['GET'])
def show_predict_form():
    if 'user' not in session:
        return redirect('/login')
    return render_template('predict.html', result=None)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        investment = float(request.form['investment'])
        debt = float(request.form['debt'])
        equity = float(request.form['equity'])

        features = np.array([[investment, debt, equity]])
        probabilities = {}

        top_shark = None
        top_proba = 0

        for shark, model in models.items():
            if hasattr(model, "predict_proba"):
                proba = model.predict_proba(features)[0][1]
                probabilities[shark.capitalize()] = round(proba * 100, 2)
                if proba > top_proba:
                    top_proba = proba
                    top_shark = shark
            else:
                probabilities[shark.capitalize()] = "N/A"

        # 🔍 Rule-based explanation (mock LDA-like logic)
        explanation = ""
        if top_shark:
            if equity > 50 and debt < 20:
                explanation = f"{top_shark.capitalize()} is interested because your equity is high and debt is low."
            elif investment > 100:
                explanation = f"{top_shark.capitalize()} prefers large investments, and yours is attractive."
            elif debt > 50:
                explanation = f"{top_shark.capitalize()} often invests in debt-heavy pitches — yours fits that pattern."
            else:
                explanation = f"{top_shark.capitalize()} sees potential in your balanced pitch."

        return render_template('predict.html', result=probabilities, explanation=explanation)

    except Exception as e:
        return render_template('predict.html', result=None, error=str(e))

@app.route('/investor')
def investor_list():
    investors = [
        {
            'full_name': 'Anupam Mittal',
            'bio': 'Founder of Shaadi.com. Serial entrepreneur and investor in tech-driven ventures.',
            'linkedin': 'https://www.linkedin.com/in/anupammittal/',
            'instagram': 'https://www.instagram.com/anupammittal.me/',
            'image': '/static/anupam.webp'
        },
        {
            'full_name': 'Ashneer Grover',
            'bio': 'Ex-MD of BharatPe. Known for his sharp wit and fearless decision-making.',
            'linkedin': 'https://www.linkedin.com/in/ashneergrover/',
            'instagram': 'https://www.instagram.com/ashneer.grover/',
            'image': '/static/asheer.jpeg'
        },
        {
            'full_name': 'Aman Gupta',
            'bio': 'Co-founder of boAt. Brings music, marketing, and madness to the table.',
            'linkedin': 'https://www.linkedin.com/in/aman-gupta/',
            'instagram': 'https://www.instagram.com/boatxaman/',
            'image': '/static/aman.webp'
        },
        {
            'full_name': 'Ghazal Alagh',
            'bio': 'Co-founder of Mamaearth. Blending wellness with entrepreneurship.',
            'linkedin': 'https://www.linkedin.com/in/ghazalalagh/',
            'instagram': 'https://www.instagram.com/ghazalalagh/',
            'image': '/static/ghazal.webp'
        },
        {
            'full_name': 'Namita Thapar',
            'bio': 'Executive Director of Emcure Pharma. A voice for women in business.',
            'linkedin': 'https://www.linkedin.com/in/namita-thapar/',
            'instagram': 'https://www.instagram.com/namitathapar/',
            'image': '/static/namita.webp'
        },
        {
            'full_name': 'Peyush Bansal',
            'bio': 'Founder of Lenskart. Visionary leader building India’s top eyewear brand.',
            'linkedin': 'https://www.linkedin.com/in/peyushbansal/',
            'instagram': 'https://www.instagram.com/peyushbansal/',
            'image': '/static/piyush.webp'
        },
        {
            'full_name': 'Vineeta Singh',
            'bio': 'Co-founder of Sugar Cosmetics. Championing bold and independent beauty.',
            'linkedin': 'https://www.linkedin.com/in/vineetasingh/',
            'instagram': 'https://www.instagram.com/vineetasng/',
            'image': '/static/vineeta.webp'
        }
    ]
    return render_template('investor.html', investors=investors)

# ✅ Submit Pitch Page
@app.route('/submit_pitch', methods=['GET', 'POST'])
def submit_pitch():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        startup = request.form['startup']
        founder = request.form['founder']
        email = request.form['email']
        summary = request.form['summary']
        investment = request.form['investment']
        equity = request.form['equity']
        file = request.files['pitch_file']

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            return render_template('submit_pitch.html', success="✅ Your pitch was submitted successfully!")
        else:
            return render_template('submit_pitch.html', error="❌ Please upload a valid PDF file.")

    return render_template('submit_pitch.html')

# ✅ Start Server
if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    print("🚀 Starting Flask server at http://127.0.0.1:5000")
    app.run(debug=True)
