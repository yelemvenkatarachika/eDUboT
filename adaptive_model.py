import time
from math import exp
import random
from database_handler import update_student_proficiency, log_quiz_attempt

# --- Constants ---
K_FACTOR = 0.5 # Learning rate for score updates (higher = faster changes)
MIN_DIFFICULTY = 0.1
MAX_DIFFICULTY = 0.9

def update_proficiency(current_score: float, is_correct: bool, difficulty: float) -> float:
    """
    Updates the student's proficiency score based on the outcome of a question
    using an ELO-like system inspired by Item Response Theory (IRT).
    """
    # Expected probability of success (logistic function)
    expected_outcome = 1.0 / (1.0 + exp(difficulty - current_score))
    
    # Actual outcome
    actual_outcome = 1.0 if is_correct else 0.0
    
    # New score calculation
    new_score = current_score + K_FACTOR * (actual_outcome - expected_outcome)
    
    # Clamp score between 0.0 and 1.0
    return max(0.0, min(1.0, new_score))

def get_next_difficulty(proficiency_score: float) -> float:
    """
    Determines the difficulty of the next question, aiming to match proficiency 
    while adding noise for variety (exploring topics/difficulty).
    """
    # Adds a small random noise for exploration/variety
    noise = random.uniform(-0.1, 0.1)
    
    next_difficulty = proficiency_score + noise
    
    # Clamp difficulty within the defined bounds
    return max(MIN_DIFFICULTY, min(MAX_DIFFICULTY, next_difficulty))

def process_quiz_submission(student_id: int, topic: str, difficulty: float, is_correct: bool):
    """
    Combines logging and score updating after a student submits an answer.
    """
    from database_handler import get_student_proficiency
    
    # 1. Get current score
    current_score = get_student_proficiency(student_id)
    
    # 2. Calculate the new proficiency score
    new_score = update_proficiency(current_score, is_correct, difficulty)
    
    # 3. Log the attempt to history
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log_quiz_attempt(student_id, topic, difficulty, is_correct, timestamp)
    
    # 4. Update the student's main score in the database
    update_student_proficiency(student_id, new_score)
    
    return new_score