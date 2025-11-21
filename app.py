from flask import Flask, request, jsonify
from rag_core import retrieve_context, generate_response, generate_quiz_question, ingest_data
from adaptive_model import get_next_difficulty, process_quiz_submission
from database_handler import get_student_proficiency
import json

app = Flask(__name__)

# --- Setup: Ingest knowledge data on startup ---
# NOTE: This loads data into memory. For large datasets, use Qdrant/Faiss.
ingest_data(file_path="knowledge_base.txt")

# --- Core API Endpoints ---

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """Handles conversational questions using RAG."""
    data = request.json
    query = data.get('message')
    
    if not query:
        return jsonify({'response': 'Please provide a message.'}), 400
    
    # RAG: 1. Retrieve context
    context = retrieve_context(query)
    # RAG: 2. Generate final response
    answer = generate_response(query, context)
    
    return jsonify({'response': answer})

@app.route('/quiz/start', methods=['POST'])
def get_next_question():
    """
    Determines next question difficulty based on student's proficiency and generates a new quiz item.
    """
    data = request.json
    student_id = data.get('student_id')
    topic = data.get('topic', 'Electronics') # Default topic
    
    if not student_id:
        return jsonify({'error': 'Student ID is required.'}), 400

    try:
        # 1. Get student's current proficiency
        current_proficiency = get_student_proficiency(student_id)
        
        # 2. Determine the required difficulty for the next question (Adaptive Logic)
        difficulty = get_next_difficulty(current_proficiency)
        
        # 3. Generate the question using the LLM (Ollama)
        quiz_data = generate_quiz_question(topic, difficulty)
        
        return jsonify({
            'question_data': quiz_data, 
            'difficulty': difficulty,
            'topic': topic,
            'proficiency': current_proficiency
        })
    except Exception as e:
        return jsonify({'error': f'An error occurred during quiz generation: {e}'}), 500

@app.route('/quiz/submit', methods=['POST'])
def submit_answer():
    """
    Processes the quiz answer, updates proficiency, logs results, and provides feedback.
    """
    data = request.json
    required_fields = ['student_id', 'topic', 'difficulty', 'is_correct']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required quiz submission data.'}), 400

    student_id = data['student_id']
    is_correct = data['is_correct']
    
    try:
        # 1. Process submission: Logs result and updates student score (ML Logic)
        new_score = process_quiz_submission(
            student_id=student_id, 
            topic=data['topic'], 
            difficulty=data['difficulty'], 
            is_correct=is_correct
        )
        
        # 2. Generate simple feedback
        feedback = "Correct! Your proficiency has been updated." if is_correct else "Incorrect. Let's review the core concept."

        return jsonify({
            'new_proficiency': new_score,
            'feedback': feedback,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({'error': f'An error occurred during submission processing: {e}'}), 500

if __name__ == '__main__':
    # Run setup script to ensure DB and tables exist
    import database_setup
    conn = database_setup.create_connection()
    if conn:
        database_setup.create_tables(conn)
        conn.close()
    
    # Run Flask application
    app.run(debug=True)