from flask import Flask, render_template, request,redirect, url_for, flash, session
import hashlib 
from flask import jsonify
import cv2
import numpy as np
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)
app.secret_key = "supersecretkey"

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client['deepfake_db']
users_collection = db['users'] 

# Dummy collection for testing
dummy_collection = db['dummy_data']

# Add a dummy entry (only if collection is empty)
if dummy_collection.count_documents({}) == 0:
    dummy_collection.insert_one({
        'title': 'Deepfake Test Video',
        'type': 'video',
        'uploaded_by': 'Test User',
        'description': 'This is a dummy deepfake video entry',
        'confidence': 85
    })

@app.route('/dummy')
def dummy():
    data = list(dummy_collection.find())
    # convert ObjectId to string
    for d in data:
        d['_id'] = str(d['_id'])
    return render_template('dummy.html', data=data)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = users_collection.find_one({'email': email, 'password': password})

        if user:
            if user:
                session['username'] = user['first_name']
                session['user_id'] = str(user['_id'])
            flash("Login Successful")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid Details")
            return redirect(url_for('login'))

    return render_template('login.html')

#dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return render_template('dashboard.html')
    else:
        return redirect(url_for('login'))

# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        birth_date = request.form['birth_date']
        phone = request.form['phone']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match")
            return redirect(url_for('register'))

        # Check if email already exists
        if users_collection.find_one({'email': email}):
            flash("Email already registered")
            return redirect(url_for('register'))

        users_collection.insert_one({
            'first_name': first_name,
            'last_name': last_name,
            'birth_date': birth_date,
            'phone': phone,
            'email': email,
            'password': password
            })
        flash("Registration Successful! Please login.")
        return redirect(url_for('login'))

    return render_template('register.html')

#profile
@app.route('/profile')
def profile():
    if 'user_id' in session:
        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})
        return render_template('profile.html', user=user)
    else:
        return redirect(url_for('login'))

# EDIT PROFILE
@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' in session:

        user = users_collection.find_one({'_id': ObjectId(session['user_id'])})

        if request.method == 'POST':
            phone = request.form['phone']
            birth_date = request.form['birth_date']
            email = request.form['email']
            password = request.form['password']

            users_collection.update_one(
                {'_id': ObjectId(session['user_id'])},
                {
                    "$set": {
                        'phone': phone,
                        'birth_date': birth_date,
                        'email': email,
                        'password': password
                    }
                }
            )

            return redirect(url_for('profile'))

        return render_template('edit_profile.html', user=user)

    return redirect(url_for('login'))
#logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect(url_for('login'))
    
# ANALYZE
@app.route('/analyze', methods=['POST'])
def analyze():
    file = request.files['file']

    if file:
        import random

        result = random.choice(["Real", "Fake"])
        confidence = round(random.uniform(60, 99), 2)

        return jsonify({
            "result": result,
            "confidence": confidence
        })

    return jsonify({
        "result": "Error",
        "confidence": 0
    })

#flask 
if __name__ == '__main__':
   app.run(host="0.0.0.0", port=5000, debug=True)