import ollama
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import json

# --- Ollama Configuration ---
EMBEDDING_MODEL = 'mxbai-embed-large' # Hugging Face Model for Embeddings (via Ollama)
LANGUAGE_MODEL = 'llama3'          # Ollama Chat Model for generation

# In-memory Vector Database (A simple list for demonstration)
VECTOR_DB = []

def generate_embedding(text: str) -> list:
    """Generates an embedding vector for a given text using Ollama."""
    try:
        response = ollama.embed(model=EMBEDDING_MODEL, prompt=text)
        return response['embedding']
    except Exception as e:
        print(f"Ollama Error: Embedding failed. Check if Ollama is running and model '{EMBEDDING_MODEL}' is pulled. Error: {e}")
        return []

def ingest_data(file_path="knowledge_base.txt"):
    """Loads knowledge chunks and populates the in-memory vector database."""
    global VECTOR_DB
    VECTOR_DB = [] # Clear existing data
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            chunks = f.readlines()
        
        for chunk in chunks:
            chunk = chunk.strip()
            if chunk:
                embedding = generate_embedding(chunk)
                if embedding:
                    VECTOR_DB.append((chunk, embedding))
        print(f"Ingestion complete. {len(VECTOR_DB)} chunks indexed.")
    except FileNotFoundError:
        print(f"FATAL: {file_path} not found. Create this file with educational content.")

def retrieve_context(query: str, top_k=3) -> list:
    """Finds the top_k most similar chunks in the VECTOR_DB."""
    if not VECTOR_DB:
        return []
        
    query_embedding = generate_embedding(query)
    if not query_embedding:
        return []

    # Calculate cosine similarity
    similarities = []
    query_vec = np.array(query_embedding)
    
    for chunk, embed_vec in VECTOR_DB:
        chunk_vec = np.array(embed_vec)
        # Using numpy/scikit-learn for fast cosine similarity calculation
        similarity = cosine_similarity([query_vec], [chunk_vec])[0][0]
        similarities.append((chunk, similarity))

    # Sort by similarity and return top K
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_k]

def generate_response(query: str, context: list) -> str:
    """Generates a chat answer using the LLM and the retrieved context (RAG)."""
    context_text = '\n'.join([f" - {c[0]}" for c in context])
    
    # System prompt for RAG Chat
    system_prompt = f"""You are a helpful and educational assistant named EduBot. 
    Use ONLY the following context to answer the user's question. 
    Do not make up information. If the context does not contain the answer, say, 'I need more information on that topic.'
    Context:
    ---
    {context_text}
    ---
    """
    
    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': query}
    ]
    
    try:
        response = ollama.chat(model=LANGUAGE_MODEL, messages=messages)
        return response['message']['content']
    except Exception as e:
        return f"LLM Error: Failed to generate response. Is Ollama service running? ({e})"

def generate_quiz_question(topic: str, difficulty: float) -> str:
    """Generates a multiple-choice quiz question based on topic and difficulty."""
    # Difficulty is a float 0.1 (Easy) to 0.9 (Hard)
    difficulty_level = "beginner" if difficulty < 0.3 else ("intermediate" if difficulty < 0.7 else "advanced")
    
    # System prompt for Quiz Generation
    prompt = f"""You are a quiz master. Generate one multiple-choice question on the topic of '{topic}' at an {difficulty_level} level. 
    The question must be returned as a JSON object with the following keys:
    'question', 'options' (list of 4 strings), 'answer' (the correct option string).
    Ensure the JSON is perfectly formatted and contains no extra text.
    """
    
    messages = [
        {'role': 'user', 'content': prompt}
    ]
    
    try:
        response = ollama.chat(model=LANGUAGE_MODEL, messages=messages)
        # Assuming the LLM returns a clean JSON string
        quiz_json = response['message']['content'].strip()
        return json.loads(quiz_json)
    except Exception as e:
        print(f"Quiz Generation Error: {e}")
        # Return a simple fallback question
        return {
            'question': f"Fallback: What is {topic}?", 
            'options': ['A', 'B', 'C', 'D'], 
            'answer': 'A'
        }
        
if __name__ == '__main__':
    # Initial data ingestion when rag_core is run directly
    # Create a dummy knowledge file first!
    with open("knowledge_base.txt", "w") as f:
        f.write("A transistor is a semiconductor device used to amplify or switch electronic signals and electrical power.\n")
        f.write("A MOSFET is a type of transistor that is widely used for switching and amplifying signals in electronic devices.\n")
        f.write("The MERN stack stands for MongoDB, Express.js, React, and Node.js. It's a popular web development stack.\n")
        
    ingest_data()
    print("\nAttempting chat...")
    context = retrieve_context("What is the MERN stack?", top_k=1)
    print(generate_response("What is the MERN stack?", context))