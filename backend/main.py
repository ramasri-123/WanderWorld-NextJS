
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import hashlib
import secrets
import hmac

app = FastAPI(title="WanderWorld API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database creation
def create_database():
    conn = sqlite3.connect("wanderworld.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            destination TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_database()


# Data models
class RegisterUser(BaseModel):
    name: str
    email: str
    password: str


class LoginUser(BaseModel):
    email: str
    password: str


class Booking(BaseModel):
    name: str
    destination: str


# Password hashing
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


@app.get("/")
def home():
    return {"message": "Welcome to WanderWorld Backend!"}


# Register API
@app.post("/register")
def register_user(user: RegisterUser):
    name = user.name.strip()
    email = user.email.strip().lower()
    password = user.password

    if not name or not email:
        raise HTTPException(
            status_code=400,
            detail="Name and email are required."
        )

    if "@" not in email or "." not in email:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid email address."
        )

    if len(password) < 6:
        raise HTTPException(
            status_code=400,
            detail="Password must contain at least 6 characters."
        )

    conn = sqlite3.connect("wanderworld.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))

    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=409,
            detail="Email already registered. Please login."
        )

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    cursor.execute(
        """INSERT INTO users (name, email, password_hash, salt)
           VALUES (?, ?, ?, ?)""",
        (name, email, password_hash, salt)
    )

    conn.commit()
    user_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Registration successful!",
        "user_id": user_id
    }


# Login API
@app.post("/login")
def login_user(user: LoginUser):
    email = user.email.strip().lower()

    conn = sqlite3.connect("wanderworld.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, name, password_hash, salt FROM users WHERE email = ?",
        (email,)
    )

    existing_user = cursor.fetchone()
    conn.close()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    user_id, name, stored_hash, salt = existing_user
    entered_hash = hash_password(user.password, salt)

    if not hmac.compare_digest(entered_hash, stored_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {
        "message": "Login successful!",
        "user_id": user_id,
        "name": name
    }


# Booking API
@app.post("/bookings")
def create_booking(booking: Booking):

    name = booking.name.strip()
    destination = booking.destination.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Please enter your name."
        )

    if destination not in ["Paris", "Manali", "Bali"]:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid destination."
        )

    conn = sqlite3.connect("wanderworld.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO bookings (name, destination) VALUES (?, ?)",
        (name, destination)
    )

    conn.commit()
    booking_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Your booking has been saved successfully!",
        "booking_id": booking_id
    }


# Get all bookings
@app.get("/bookings")
def get_bookings():

    conn = sqlite3.connect("wanderworld.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bookings")
    rows = cursor.fetchall()

    conn.close()

    return [
        {
            "id": row[0],
            "name": row[1],
            "destination": row[2]
        }
        for row in rows
    ]
