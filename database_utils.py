import mysql.connector
import hashlib
from datetime import datetime
import pandas as pd

# ⚠️ IMPORTANT: Replace 'Your_Project_Password' with your actual password for Ajay.
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'Ajay',
    'password': 'Your_Project_Password',
    'database': 'query_management_db'
}

def get_db_connection():
    """Establishes and returns a MySQL database connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        # In a real app, this should log the error and not print
        print(f"Error connecting to MySQL: {err}")
        return None

def hash_password(password):
    """Hashes the password using SHA-256 for secure storage.pdf]."""
    return hashlib.sha256(password.encode()).hexdigest()

# --- User Management Functions ---

def add_user(username, password, role):
    """Inserts a new user into the 'users' table."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    hashed_pwd = hash_password(password)
    
    query = "INSERT INTO users (username, hashed_password, role) VALUES (%s, %s, %s)"
    cursor = conn.cursor()
    try:
        cursor.execute(query, (username, hashed_pwd, role))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error adding user: {err}")
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def verify_user(username, password):
    """Checks the username and password against the 'users' table.pdf]."""
    conn = get_db_connection()
    if conn is None:
        return (False, None)

    hashed_pwd = hash_password(password)
    
    query = "SELECT role FROM users WHERE username = %s AND hashed_password = %s"
    cursor = conn.cursor()
    try:
        cursor.execute(query, (username, hashed_pwd))
        result = cursor.fetchone()
        if result:
            return (True, result[0]) # Returns (True, 'Client' or 'Support')
        else:
            return (False, None)
    except mysql.connector.Error as err:
        print(f"Error verifying user: {err}")
        return (False, None)
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

# --- Query Management Functions ---

def insert_new_query(mail_id, mobile_number, query_heading, query_description):
    """Inserts a new query with status 'Open' and current timestamp.pdf]."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    query_created_time = datetime.now()
    
    query = """
    INSERT INTO queries 
    (mail_id, mobile_number, query_heading, query_description, query_created_time) 
    VALUES (%s, %s, %s, %s, %s)
    """
    cursor = conn.cursor()
    try:
        cursor.execute(query, (mail_id, mobile_number, query_heading, query_description, query_created_time))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error inserting query: {err}")
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

def fetch_all_queries():
    """Fetches all query data for the Support Dashboard."""
    conn = get_db_connection()
    if conn is None:
        return pd.DataFrame()
    
    # Ordering by time ensures the newest queries are on top
    query = "SELECT query_id, mail_id, mobile_number, query_heading, status, query_created_time, query_closed_time FROM queries ORDER BY query_created_time DESC"
    
    try:
        df = pd.read_sql_query(query, conn)
        return df
    except Exception as e:
        print(f"Error fetching queries: {e}")
        return pd.DataFrame()
    finally:
        if conn and conn.is_connected():
            conn.close()

def close_query(query_id, support_feedback):
    """Updates the status to 'Closed' and sets the query_closed_time.pdf]."""
    conn = get_db_connection()
    if conn is None:
        return False
        
    query_closed_time = datetime.now()
    
    # Note: If you want to store support_feedback permanently, you must add a column (e.g., 'support_feedback' TEXT) to your 'queries' table first.
    
    # We only update status and closed time here as per the standard schema.
    query = "UPDATE queries SET status = 'Closed', query_closed_time = %s WHERE query_id = %s"
    cursor = conn.cursor()
    try:
        cursor.execute(query, (query_closed_time, query_id))
        conn.commit()
        return True
    except mysql.connector.Error as err:
        print(f"Error closing query: {err}")
        return False
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()