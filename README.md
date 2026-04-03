# Smart Downloads AI / AI Downloads Organizer

**Smart Downloads AI** is an intelligent, locally-hosted background utility that automatically organizes and indexes your `Downloads` folder using semantic AI. By leveraging **Llama 3.2** (via Ollama) and **ChromaDB**, it categorizes newly downloaded files by assessing their content and maintains a highly searchable local vector database so you can find any downloaded file using natural language queries.

## 🚀 Features

- **Automated AI Categorization**: Reads the content of your downloaded files (PDFs, text, images, etc.) and asks Llama 3.2 to place them into dynamically managed semantic categories.
- **Symlink Management**: Instead of painfully moving your files and breaking paths, this utility creates clean, categorized symbolic links within a `_CATEGORIES_` folder in your `Downloads` directory.
- **Semantic File Searching**: Forget exact file names. Search for downloaded files based on their *content* and meaning using a local ChromaDB instance directly from the interactive shell.
- **Background Watchdog**: Silently monitors the `Downloads` folder in real-time. Immediately categorizes new files as they stream in and dynamically cleans up dangling symlinks and vector database states when files are deleted.
- **100% Local & Private**: Relies entirely on your own machine. Data index embeddings, database records, and AI inferences do not leave your system.

## 📋 Prerequisites

To run this project, make sure you have the following installed on your machine:
- **Python 3.10+**
- **Ollama** installed and actively running.
- **Llama 3.2 Model**: Pulled via Ollama (`ollama run llama3.2`).

## 🛠️ Installation

1. **Clone or Download** the repository to your local machine.
2. **Navigate** into the project directory:
   ```bash
   cd ~/works/smart_downloads_ai
   ```
3. **Set up a Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
4. **Install Dependencies**:
   Install the required libraries (ChromaDB, Pydantic, Ollama Python Client, Watchdog, etc.) using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Usage

To start the system, ensure the virtual environment is activated and execute the main entry file:

```bash
python main.py
```

**Upon startup, the application will:**
1. Quickly run an initial scan of your `Downloads` directory, indexing any newly added or un-indexed files.
2. Begin monitoring the directory in the background.
3. Open an interactive command-line interface.

**Interactive Shell:**
You can just type your query directly into the shell to find a file.

Example:
```
Ready. Type search queries to find downloaded files. Type 'exit' to quit.
> that one electric bill from last summer
Matches found (most similar first):
  1. /home/userr/Downloads/electric_bill_july_2025.pdf
  2. /home/userr/Downloads/utility_statement.pdf
```
Type `exit` or `quit` to cleanly terminate the background monitor and exit.

## 🗂️ Project Structure

- `main.py`: The entry point that initializes the databases, scans the directory, fires up the background `watchdog`, and hosts the interactive search prompt.
- `processor.py`: Contains the `Processor` layer that handles extracting file text, calling Ollama for AI categorization, and orchestrating symlink creation/deletion.
- `db.py`: The data-layer script coordinating the connection payload logic between local `SQLite` (for processing state locks) and `ChromaDB` (for fast semantic search).
- `monitor.py`: The `watchdog` abstraction class wrapping `on_created` and `on_deleted` system events natively on your OS.
- `document_reader.py`: Utility functions required for safely retrieving and decoding text from differing document types.
- `config.py`: File housing configurable directories like `DOWNLOADS_DIR` and generic variables.
