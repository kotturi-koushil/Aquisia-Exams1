from flask import ( 
    Flask, render_template, request, redirect, url_for, flash, session, jsonify, 
)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
import sqlite3
from dotenv import load_dotenv
from functools import wraps
import random
from faker import Faker
from datetime import datetime
import matplotlib
import razorpay
import time
import matplotlib.pyplot as plt
from io import BytesIO
import base64
import json

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", os.urandom(24))
app.config["UPLOAD_FOLDER"] = "uploads"

def get_db_connection():
    """Create and return a new database connection"""
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    """Initialize database tables if they don't exist"""
    conn = None
    curr = None
    try:
        conn = get_db_connection()
        curr = conn.cursor()
        
        curr.execute(
            """ 
            CREATE TABLE IF NOT EXISTS questions(
                day INT,
                question TEXT,
                option_a VARCHAR(255),
                option_b VARCHAR(255),
                option_c VARCHAR(255),
                option_d VARCHAR(255),
                correct_option INT,
                subject VARCHAR(255),
                topic text,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        curr.execute(
            """ 
            CREATE TABLE IF NOT EXISTS syllabus (
                day INT PRIMARY KEY,
                topic TEXT NOT NULL,
                description TEXT
            )
            """
        )
        curr.execute(
            """ 
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(15) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                category VARCHAR(50) NOT NULL,
                district VARCHAR(50) NOT NULL,
                password VARCHAR(200) NOT NULL,
                subscription bool,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        curr.execute(
            """ 
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INT PRIMARY KEY,
                user_email VARCHAR(255) NOT NULL,
                day INT NOT NULL,
                total_score INT NOT NULL,
                total_questions INT NOT NULL,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                attempts INT,
                district VARCHAR(255),
                FOREIGN KEY (user_email) REFERENCES users(email),
                UNIQUE (user_email, day)
            )
            """
        )
        # Create subject_results table exactly as specified
        curr.execute(
            """ 
            CREATE TABLE IF NOT EXISTS subject_results (
                id INT PRIMARY KEY,
                user_email VARCHAR(255) NOT NULL,
                day INT NOT NULL,
                subject VARCHAR(255) NOT NULL,
                correct_answers INT NOT NULL,
                total_questions INT NOT NULL,
                percentage INT NOT NULL,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_email) REFERENCES users(email),
                UNIQUE (user_email, day, subject)
            )
            """
        )
        conn.commit()
    except Exception as e:
        print(f"Database initialization error: {str(e)}")
    finally:
        if curr:
            curr.close()
        if conn:
            conn.close()

# Initialize database tables
initialize_database()

def login_required(f):
    """Decorator to ensure user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            # Store the original URL the user was trying to access
            session["next_url"] = request.url
            flash("You must register or login to access this page", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# Rest of your code remains the same
