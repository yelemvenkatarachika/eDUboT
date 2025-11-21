import sqlite3

DATABASE_NAME = 'edubot_data.db'

def create_connection():
    """Creates a database connection to the SQLite database."""
    conn = None
    try:
        # If the file doesn't exist, it will be created
        conn = sqlite3.connect(DATABASE_NAME)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
    return conn

def create_tables(conn):
    """Creates the tables for students and quiz history."""
    
    # Students table: Stores basic info and the core proficiency score (for adaptive logic)
    sql_create_students_table = """ CREATE TABLE IF NOT EXISTS students (
                                        id INTEGER PRIMARY KEY,
                                        student_name TEXT NOT NULL,
                                        proficiency_score REAL DEFAULT 0.5
                                    ); """
    
    # Quiz History table: Stores detailed log of every question for analytics and ML model training
    sql_create_quiz_history_table = """ CREATE TABLE IF NOT EXISTS quiz_history (
                                            id INTEGER PRIMARY KEY,
                                            student_id INTEGER NOT NULL,
                                            topic TEXT NOT NULL,
                                            question_difficulty REAL NOT NULL,
                                            is_correct INTEGER NOT NULL, -- 1 for correct, 0 for incorrect
                                            timestamp TEXT NOT NULL,
                                            FOREIGN KEY (student_id) REFERENCES students (id)
                                        ); """
    try:
        c = conn.cursor()
        c.execute(sql_create_students_table)
        c.execute(sql_create_quiz_history_table)
        conn.commit()
        print("SQLite tables created successfully.")
    except sqlite3.Error as e:
        print(f"Error creating tables: {e}")

if __name__ == '__main__':
    # Initialize the database
    conn = create_connection()
    if conn is not None:
        create_tables(conn)
        
        # Insert a dummy student for testing the APIs
        conn.execute("INSERT OR IGNORE INTO students (id, student_name, proficiency_score) VALUES (?, ?, ?)", (1, 'Test Student', 0.5))
        conn.commit()
        
        conn.close()