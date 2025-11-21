import sqlite3
from database_setup import DATABASE_NAME

def get_student_proficiency(student_id: int) -> float:
    """Retrieves the current proficiency score for a student."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT proficiency_score FROM students WHERE id = ?", (student_id,))
    result = cursor.fetchone()
    conn.close()
    
    # Default to 0.5 if student is not found
    return result[0] if result else 0.5

def update_student_proficiency(student_id: int, new_score: float) -> bool:
    """Updates the student's proficiency score."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE students SET proficiency_score = ? WHERE id = ?",
            (new_score, student_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as e:
        print(f"DB Error updating score: {e}")
        return False
    finally:
        conn.close()

def log_quiz_attempt(student_id: int, topic: str, difficulty: float, is_correct: bool, timestamp: str):
    """Logs a single question attempt to the quiz_history table."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO quiz_history VALUES (NULL, ?, ?, ?, ?, ?)",
            (student_id, topic, difficulty, 1 if is_correct else 0, timestamp)
        )
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"DB Error logging attempt: {e}")
        return False
    finally:
        conn.close()

# You would add more functions here for fetching analytics data later