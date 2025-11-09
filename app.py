import tempfile
from datetime import datetime
import streamlit as st
import re
from langchain_ollama.embeddings import OllamaEmbeddings
from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.vectordb.chroma import ChromaDb
from langchain_community.document_loaders import PyPDFLoader 
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
) 
from langchain_core.documents import Document

# --- Constants ---
COLLECTION_NAME = "Local_RAG"
OLLAMA_EMBEDDING_MODEL = "nomic-embed-text"
OLLAMA_REASONING_MODEL = "gemma3:1b" # Your Choice of Ollama Model

# --- Initialize Ollama Embeddings ---
try:
    EMBEDDING_MODEL = OllamaEmbeddings(
        model=OLLAMA_EMBEDDING_MODEL, base_url="http://localhost:8501" # Adjust if needed
    )
except Exception as e:
    st.error(f"Failed to initialize Ollama embeddings. Is Ollama running? Error: {e}")
    st.stop()


# --- Streamlit App Initialization ---
st.title("🤖 100% Local RAG Agent (Ollama - Gemma3:1B)")

# --- Session State Initialization ---
session_defaults = {
    "chroma_path": "./chroma_db",
    "model_version": OLLAMA_REASONING_MODEL,
    "vector_store": None,
    "processed_documents": [],
    "history": [],
    "rag_enabled": True,
}

for key, value in session_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# --- Sidebar Configuration ---
st.sidebar.header("🤖 Agent Configuration")
st.session_state.model_version = st.sidebar.text_input(
    "Ollama Model Name",
    value=st.session_state.model_version,
    help="Model to use for reasoning (e.g., 'llama3.1', 'mistral', 'gemma3:1b').",
)

st.sidebar.header("🔍 RAG Configuration")
st.session_state.rag_enabled = st.sidebar.toggle(
    "Enable RAG Mode", value=st.session_state.rag_enabled
)

if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.history = []
    st.rerun()

# --- Initialize ChromaDB ---
def init_chroma():
    chroma = ChromaDb(
        collection=COLLECTION_NAME,
        path=st.session_state.chroma_path,
        embedder=EMBEDDING_MODEL,
        persistent_client=True,
    )

    try:
        chroma.client.get_collection(name=COLLECTION_NAME)
    except Exception:
        chroma.create()

    return chroma


# --- Split Documents into Chunks ---
def split_texts(documents):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    split_docs = text_splitter.split_documents(documents)
    return [
        Document(page_content=chunk.page_content, metadata=chunk.metadata)
        for chunk in split_docs
        if chunk.page_content.strip()
    ]


# --- Process PDF Files ---
def process_pdf(uploaded_file):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(uploaded_file.read())
            loader = PyPDFLoader(tmp_file.name)
            documents = loader.load()

        for doc in documents:
            doc.metadata.update(
                {
                    "source_type": "pdf",
                    "file_name": uploaded_file.name,
                    "timestamp": datetime.now().isoformat(),
                }
            )

        return split_texts(documents)
    except Exception as e:
        st.error(f"📄 PDF processing error: {str(e)}")
        return []


# --- Generate Summary ---
def generate_summary(text):
    """Generates a summary for the provided text."""
    summary_prompt = f"Summarize the following content:\n\n{text}"
    summary_agent = Agent(
        name="Summary Agent",
        model=Ollama(
            id=st.session_state.model_version
        ),
        instructions="Generate a concise summary for the provided text.",
        markdown=True,
    )
    summary = summary_agent.run(summary_prompt).content
    return summary


# --- Generate Follow-up Questions ---
def generate_followup_questions(text):
    followup_prompt = f"""
You are an AI assistant.

TASK:
- Read the following text carefully, Don't go for summarization or overview analysis, just Generate Questions.
- Generate exactly **5 questions** that test understanding of the **key points**.
- **DO NOT** summarize, explain, or give an overview.
- **ONLY** output the 5 questions in a numbered list format.

Example format:
1. [Question 1]
2. [Question 2]
3. [Question 3]
4. [Question 4]
5. [Question 5]

TEXT:
{text}
"""

    followup_agent = Agent(
        name="Follow-up Question Agent",
        model=Ollama(
            id=st.session_state.model_version
            # base_url="http://localhost:11434" # <-- REMOVE THIS
        ),  # Use selected model
        instructions=["Only output 5 numbered questions."],
        markdown=True,
    )

    questions = followup_agent.run(followup_prompt).content
    return questions


def filter_think_tags(response):
    return re.sub(r"<think>.*?</think>", "", response, flags=re.DOTALL)


def get_rag_agent():
    return Agent(
        name="RAG Agent",
        model=Ollama(
            id=st.session_state.model_version
            # base_url="http://localhost:11434" # <-- REMOVE THIS
        ),  # Use selected Ollama model
        instructions="Use the retrieved documents and context to answer the user's question in an explained way with examples. If the context is empty or irrelevant, state that you cannot answer based on the provided documents.",
        markdown=True,
    )


def retrieve_documents(prompt, vector_store, COLLECTION_NAME):
    vector_store = chroma_client.client.get_collection(name=COLLECTION_NAME)
    results = vector_store.query(query_texts=[prompt], n_results=5)
    docs = results.get("documents", [[]])[0]
    has_docs = len(docs) > 0
    return docs, has_docs


# --- Chat Interface ---
prompt = st.chat_input("Ask your question...")

# --- Handling File Upload ---
if st.session_state.rag_enabled:
    chroma_client = init_chroma()

    st.sidebar.header("📁 Data Upload")
    uploaded_files = st.sidebar.file_uploader(
        "Upload PDFs", 
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            if uploaded_file.name not in st.session_state.processed_documents:
                with st.spinner(f"Processing '{uploaded_file.name}'..."):
                    data = process_pdf(uploaded_file)
                    if data:
                        ids = [
                            f"{uploaded_file.name}_{i}" for i in range(len(data))
                        ]
                        texts = [doc.page_content for doc in data]
                        metadatas = [doc.metadata for doc in data]

                        collection = chroma_client.client.get_collection(name=COLLECTION_NAME)
                        collection.add(ids=ids, documents=texts, metadatas=metadatas)

                        document_text = " ".join(
                            [doc.page_content for doc in data]
                        )
                        follow_up_questions = generate_followup_questions(
                            document_text
                        )

                        st.session_state.history.append(
                            {
                                "role": "assistant",
                                "content": f"I've finished processing '{uploaded_file.name}'. Here are some suggested questions:\n\n{follow_up_questions}",
                            }
                        )

                        st.session_state.processed_documents.append(uploaded_file.name)
        
        if any(f.name not in st.session_state.processed_documents for f in uploaded_files):
            st.rerun()

# --- Display Chat History ---
for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# --- Processing User Query ---
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    context, docs = "", []

    if st.session_state.rag_enabled:
        with st.spinner("Retrieving documents..."):
            docs, has_docs = retrieve_documents(prompt, chroma_client, COLLECTION_NAME)
            if has_docs:
                context = "\n\n".join(docs)
            else:
                context = "No relevant documents found."
    else:
        context = "RAG is disabled."

    with st.spinner(f"Asking {st.session_state.model_version}..."):
        rag_agent = get_rag_agent()
        response = rag_agent.run(f"Context: {context}\n\nQuestion: {prompt}").content

        clean_response = filter_think_tags(response)
        st.session_state.history.append(
            {"role": "assistant", "content": clean_response}
        )
        st.chat_message("assistant").write(clean_response)