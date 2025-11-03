# 💬 Simple Chat Application with Ollama

This project implements a real-time chat server using **Flask** and **SQLite**, integrating with a local large language model (LLM) server via **Ollama**. The application maintains conversation history in a local database to provide context for the AI.

-----

## 🚀 Setup and Installation

Follow these steps to set up the necessary Python environment and dependencies.

### 1\. Project Setup and Virtual Environment (venv)

It is highly recommended to use a virtual environment to manage dependencies.

1.  **Create a virtual environment:**

    ```bash
    python -m venv venv
    ```

2.  **Activate the virtual environment:**

      * **On Windows:**

        ```bash
        .\venv\Scripts\activate
        ```

      * **On macOS/Linux:**

        ```bash
        source venv/bin/activate
        ```

    **(Your terminal prompt should now show `(venv)` indicating the environment is active.)**

3.  **Install Required Python Libraries:**
    You need `Flask` for the web server and `openai` (which works with Ollama's API compatibility layer) for the AI model.

    ```bash
    pip install Flask openai
    ```

-----

### 2\. Ollama Server Setup

This application relies on the local Ollama service to serve the `llama3.2` model on `http://localhost:11434`.

1.  **Download and Install Ollama:**
    Ensure you have the **Ollama** application installed and running on your system.

2.  **Run the `llama3.2` model:**
    Open a separate terminal window (or ensure Ollama is running in the background) and download/run the specific model used in the `app.py` file:

    ```bash
    ollama run llama3.2
    ```

    This command will download the model if it's not present and start serving it locally on the required API port (`11434`). You can minimize this terminal, but **keep Ollama running**.

-----

## 💻 Running the Application

Once the virtual environment is active and Ollama is running the `llama3.2` model, you can start the Flask server.

1.  **Ensure your `venv` is active** (see Step 1.2).

2.  **Run the application script:**

    ```bash
    python app.py
    ```

You should see output similar to this:

```
 * Debug mode: on
 * Running on http://0.0.0.0:5000 (Press CTRL+C to quit)
```

The server is now running and is ready to handle chat requests on http://127.0.0.1:5000/. It will create a local SQLite database file on server named chat_history.db to store the conversation history.
