# Local_RAG_Agent
A fully local Retrieval-Augmented Generation (RAG) application powered by Ollama and Streamlit. This application allows you to upload PDF documents, store them in a local vector database, and query them using a local AI model, all without relying on external APIs.

## 📋 Prerequisites

- **Python 3.8+**
- **Ollama** installed and running locally
- Basic familiarity with command line operations

## 🚀 Setup Instructions

### 1. Install Ollama

Download and install Ollama from the official website:
- **Website**: [https://ollama.ai](https://ollama.ai)
- **Installation**: Follow the instructions for your operating system (Windows, macOS, or Linux)

After installation, verify Ollama is running:
```bash
ollama --version
```

### 2. Pull Required Ollama Models

Pull the embedding model and reasoning model:

```bash
# For embeddings (required)
ollama pull nomic-embed-text

# For reasoning (default model)
ollama pull gemma3:1b
```

**Optional**: You can also pull other models for reasoning:
```bash
ollama pull llama3.1
ollama pull mistral
ollama pull gemma2
```

### 3. Clone or Download the Project

```bash
# If using git
git clone <your-repository-url>
cd <project-folder>

# Or simply create a folder and place the Python file there
```

### 4. Install Python Dependencies

Create a virtual environment (recommended):

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

Install required Python packages:

```bash
pip install streamlit
pip install langchain-ollama
pip install agno
pip install langchain-community
pip install langchain-text-splitters
pip install langchain-core
pip install pypdf
pip install chromadb
```

**Or** create a `requirements.txt` file with the following content:

```txt
streamlit>=1.28.0
langchain-ollama>=0.1.0
agno>=0.1.0
langchain-community>=0.0.20
langchain-text-splitters>=0.0.1
langchain-core>=0.1.0
pypdf>=3.17.0
chromadb>=0.4.0
```

Then install:
```bash
pip install -r requirements.txt
```

### 5. Ensure Ollama Service is Running

Before running the application, make sure Ollama is running:

```bash
# Start Ollama service (if not already running)
ollama serve
```

This should start Ollama on `http://localhost:11434`

### 6. Run the Application

```bash
streamlit run app.py
```

Replace `app.py` with the actual name of your Python file.

The application should open in your default web browser at `http://localhost:8501`

## 📖 Usage

### Upload Documents
1. Enable **RAG Mode** in the sidebar (enabled by default)
2. Click **"Upload PDF"** in the sidebar
3. Select a PDF file from your computer
4. Wait for processing—the app will automatically generate 5 follow-up questions

### Ask Questions
1. Type your question in the chat input at the bottom
2. The agent will retrieve relevant document chunks and generate an answer
3. Responses are based on the uploaded documents

### Configuration Options

- **Ollama Model Name**: Change the reasoning model (default: `gemma3:1b`)
- **Enable RAG Mode**: Toggle document retrieval on/off
- **Clear Chat History**: Reset the conversation

## 🛠️ Troubleshooting

### Ollama Connection Error
**Problem**: `Failed to initialize Ollama embeddings`

**Solution**:
- Ensure Ollama is running: `ollama serve`
- Verify it's accessible at `http://localhost:11434`
- Check if the embedding model is pulled: `ollama list`

### Model Not Found
**Problem**: Model `gemma3:1b` not found

**Solution**:
```bash
ollama pull gemma3:1b
```

### ChromaDB Issues
**Problem**: Database errors or permission issues

**Solution**:
- Delete the `chroma_db` folder and restart the app
- Ensure you have write permissions in the project directory

### Slow Performance
**Problem**: Responses are very slow

**Solution**:
- Use a smaller model like `gemma3:1b` (default)
- Reduce document chunk sizes in the code
- Ensure your system has adequate RAM (8GB+ recommended)

## 📁 Project Structure

```
project-folder/
│
├── app.py                 # Main Streamlit application
├── chroma_db/             # Vector database storage (auto-created)
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## ⚙️ System Requirements

- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 5GB+ for models and vector database
- **CPU**: Multi-core processor recommended
- **OS**: Windows 10+, macOS 10.15+, or Linux

## 🔒 Privacy & Security

- **100% Local**: All processing happens on your machine
- **No API Keys**: No external API calls or data sharing
- **Offline Capable**: Works without internet connection (after models are downloaded)

## 📝 Notes

- The first query after uploading a document may be slower as the vector database initializes
- Larger documents will take longer to process and may require more RAM
- You can upload multiple PDFs—they will all be stored in the same collection

## 🤝 Support

If you encounter issues:
1. Check that Ollama is running: `ollama serve`
2. Verify models are installed: `ollama list`
3. Review error messages in the Streamlit interface
4. Check the terminal/console for detailed error logs

---

**Enjoy your fully local RAG experience! 🎉**
