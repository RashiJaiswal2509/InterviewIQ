import sqlite3

DB_NAME = "sessions.db"


# Database connection helper
def connect_db():
    return sqlite3.connect(DB_NAME)


# Create tables
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    # Sessions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        role TEXT NOT NULL,
        company TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        score REAL NOT NULL,
        emotion TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


# Create new user
def create_user(username, email, password):
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
        INSERT INTO users(username, email, password)
        VALUES (?, ?, ?)
        """, (username, email, password))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# Get user by email
def get_user(email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM users
    WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    return user


# Added for forgot password (important)
def get_user_by_email(email):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM users
    WHERE email = ?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    return user


# Get user by username
def get_user_by_username(username):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM users
    WHERE username = ?
    """, (username,))

    user = cursor.fetchone()
    conn.close()

    return user


# Update password
def update_password(email, new_password):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE users
    SET password = ?
    WHERE email = ?
    """, (new_password, email))

    conn.commit()
    conn.close()


# Insert interview session
def insert_session(username, role, company, question, answer, score, emotion):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO sessions(
        username,
        role,
        company,
        question,
        answer,
        score,
        emotion
    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        username,
        role,
        company,
        question,
        answer,
        score,
        emotion
    ))

    conn.commit()
    conn.close()


# Dashboard stats
def get_dashboard_data(username):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*), AVG(score), MAX(score), MIN(score)
    FROM sessions
    WHERE username = ?
    """, (username,))

    data = cursor.fetchone()
    conn.close()

    return data
    return data
