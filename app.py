import sqlite3
import os
from flask import Flask, request, jsonify, g, render_template
from openai import OpenAI # Used for the Ollama API call

# --- Configuration Constants ---
DATABASE_NAME = 'chat_history.db'
BOT_NAME = "Chatbot"
SYSTEM_PROMPT = f"You are a friendly and concise assistant named {BOT_NAME}. You respond to user queries based on the conversation history provided. Keep your answers brief and helpful."

# --- Flask App Initialization ---
app = Flask(__name__)

# --- Database Management ---

def get_db_connection():
    """Establishes and returns a database connection, storing it in Flask's 'g' object."""
    # If a connection doesn't exist for the current request context, create one
    if 'db' not in g:
        g.db = sqlite3.connect(
            DATABASE_NAME,
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row  # Allows accessing columns by name
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    """Closes the database connection at the end of the request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Initializes the database and creates the messages table if it doesn't exist."""
    conn = get_db_connection()
    conn.execute(
        'CREATE TABLE IF NOT EXISTS messages (role TEXT NOT NULL, content TEXT NOT NULL)'
    )
    conn.commit()
    close_db() # Close connection immediately after init

# --- AI Interaction Logic ---

def getAnswer(role: str, message: str) -> str:
    """
    Inserts user message, queries conversation history, calls the AI, 
    inserts the AI response, and returns the AI response.
    """
    conn = get_db_connection()
    c = conn.cursor()

    # 1. Insert user message to DB
    c.execute("INSERT INTO messages (role, content) values (?, ?)", (role, message))
    conn.commit()

    # 2. Retrieve previous 10 messages + the new user message (total 11)
    # The ORDER BY rowid DESC and LIMIT 11 gets the most recent messages efficiently
    c.execute("SELECT role, content FROM messages ORDER BY rowid DESC LIMIT 11")
    
    # Corrected: Use row[0] for role and row[1] for content (assuming standard table schema)
    # Using row_factory=sqlite3.Row, we can access by index or name
    previous_messages = [{"role": row['role'], "content": row['content']} for row in c.fetchall()]
    
    # Reverse to put them in chronological order
    previous_messages = list(reversed(previous_messages))

    # 3. Add system prompt to the start of the message history
    previous_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + previous_messages

    # 4. Call the AI Model (Ollama)
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

    response = client.chat.completions.create(
        model="llama3.2",
        messages=previous_messages,
        temperature=0.7,
    )

    bot_response = response.choices[0].message.content.strip()

    # 5. Insert bot response to DB
    c.execute("INSERT INTO messages (role, content) values (?, ?)", (BOT_NAME, bot_response))
    conn.commit()

    return bot_response

# --- Flask Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/echo', methods=['POST'])
def echo():
    """
    Handles POST requests to the /echo endpoint.
    It expects JSON data with a 'message' field and echoes it back.
    """
    try:
        # Get the JSON data sent from the client
        data = request.json
        
        # Extract the message. If data or 'message' key is missing, this will raise an error.
        message = data['MESSAGE']

        # Return the echoed message in a JSON format
        return jsonify({'FROM': BOT_NAME, 'MESSAGE': message})

    except Exception as e:
        # Basic error handling if request is not valid JSON or lacks the 'message' key
        app.logger.error(f"Error processing request: {e}")
        return jsonify({'FROM': 'Error', 'MESSAGE': 'Invalid request format. Expected JSON with a "message" key.'}), 400

@app.route('/chat', methods=['POST'])
def chat():
    """
    Handles POST requests from the frontend, processes the message, 
    and returns the AI's chat response.
    """
    try:
        data = request.json
        message = data['message']
        
        # Use a consistent role for the user
        user_role = "user" 

        # Get AI response via the integrated function
        ai_response = getAnswer(user_role, message)

        # Return the AI response to the frontend
        return jsonify({'FROM': BOT_NAME, 'MESSAGE': ai_response})

    except Exception as e:
        # Catch exceptions related to missing JSON, database, or Ollama connection
        error_message = f"An error occurred: {e}. Check your Ollama server connection."
        app.logger.error(error_message)
        return jsonify({'FROM': 'Error', 'MESSAGE': error_message}), 500

@app.route('/history', methods=['GET'])
def get_history():
    """
    Handles GET requests to retrieve the full conversation history.
    """
    try:
        conn = get_db_connection()
        # Fetch all messages ordered chronologically (oldest first)
        messages = conn.execute('SELECT role, content FROM messages ORDER BY rowid ASC').fetchall()
        
        # Convert the list of sqlite3.Row objects to a list of dictionaries for JSON serialization
        history = [dict(row) for row in messages]
        
        return jsonify(history), 200

    except Exception as e:
        error_message = f"An error occurred while fetching history: {e}"
        app.logger.error(error_message)
        return jsonify({'FROM': 'Error', 'MESSAGE': error_message}), 500


# Run the application
if __name__ == '__main__':
    # Initialize the database file
    # FIX: Ensure init_db runs within the application context for correct setup
    with app.app_context():
        init_db()
    
    # Running the application
    app.run(debug=True, host='0.0.0.0', port=5000)