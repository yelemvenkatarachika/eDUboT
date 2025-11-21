import os

# --- General Flask Configuration ---
# Set to True for development; remember to set to False in production
DEBUG = True
# Crucial for security (sessions, cookies, etc.) - CHANGE THIS IN PRODUCTION
SECRET_KEY = 'super-secret-development-key-change-me'
TESTING = False
FLASK_ENV = 'development'

# --- Database Configuration ---
# Note: Since you're using raw SQLite in the other files, 
# this setting is mainly for reference/future integration with an ORM like Flask-SQLAlchemy
DATABASE_URI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edubot_data.db')
DATABASE_NAME = 'edubot_data.db'
KNOWLEDGE_BASE_PATH = 'knowledge_base.txt'

# --- Ollama/LLM Configuration (Used by rag_core.py) ---
# Ensure these models are pulled locally using `ollama pull model_name`
OLLAMA_HOST = 'http://localhost:11434'  # Default Ollama API host
LLM_LANGUAGE_MODEL = 'llama3'           # LLM for generation (chat, quiz questions)
LLM_EMBEDDING_MODEL = 'mxbai-embed-large' # LLM for text embedding (RAG vectorization)

# --- Adaptive Model Configuration (Used by adaptive_model.py) ---
K_FACTOR = 0.5  # Learning rate for proficiency score updates
MIN_DIFFICULTY = 0.1
MAX_DIFFICULTY = 0.9

# --- CORS Configuration (Needed for Frontend/Backend communication) ---
# If your frontend is running on a different port (e.g., React on 3000), 
# you need to allow it access to the Flask API.
FRONTEND_URL = 'http://localhost:3000' # Change this to your actual frontend address