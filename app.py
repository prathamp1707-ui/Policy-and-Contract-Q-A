
import hashlib
import os

import streamlit as st
from dotenv import load_dotenv

from pdf_processor import extract_pages, chunk_pages, validate_pdf
from embeddings import EmbeddingEngine
from retrieval import VectorStore
from answer_generator import generate_answer, NotFoundError


# Load environment variables
load_dotenv()

# Application configuration
st.set_page_config(
    page_title="Policy & Contract Q&A",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Policy & Contract Q&A")
st.caption(
    "Upload a PDF and ask questions. "
    "Gemini generates embeddings and answers using relevant document passages."
)

MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "20"))

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001"
)


# Initialize Streamlit session state
if "document_hash" not in st.session_state:
    st.session_state.document_hash = None

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "document_name" not in st.session_state:
    st.session_state.document_name = None


# Create and cache the embedding engine
@st.cache_resource
def get_embedding_engine(model_name):
    return EmbeddingEngine(model_name)


# Sidebar
with st.sidebar:
    st.header("📁 Document")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    st.caption(f"Maximum file size: {MAX_FILE_MB} MB")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()


# Stop if no PDF has been uploaded
if uploaded_file is None:
    st.info("Please upload a PDF document to begin.")
    st.stop()


# Read uploaded PDF
pdf_bytes = uploaded_file.getvalue()

current_hash = hashlib.sha256(pdf_bytes).hexdigest()


# Validate file size
if len(pdf_bytes) > MAX_FILE_MB * 1024 * 1024:
    st.error(
        f"File is too large. Maximum allowed size is {MAX_FILE_MB} MB."
    )
    st.stop()


# Process a new PDF
if current_hash != st.session_state.document_hash:

    try:
        validate_pdf(
            pdf_bytes,
            uploaded_file.name,
            MAX_FILE_MB
        )

        with st.spinner(
            "Reading PDF and creating embeddings using Gemini..."
        ):

            # Step 1: Extract text from PDF
            pages = extract_pages(pdf_bytes)

            if not pages:
                st.error(
                    "No readable text was found. "
                    "Scanned PDFs require OCR."
                )
                st.stop()

            # Step 2: Create text chunks
            chunks = chunk_pages(
                pages,
                chunk_size=500,
                overlap=80
            )

            if not chunks:
                st.error("No text chunks could be created.")
                st.stop()

            # Step 3: Generate Gemini embeddings
            engine = get_embedding_engine(EMBEDDING_MODEL)

            vectors = []

            batch_size = 50

            for start in range(0, len(chunks), batch_size):

                batch_chunks = chunks[start:start + batch_size]

                batch_vectors = engine.encode(
                    [chunk["text"] for chunk in batch_chunks],
                    task_type="RETRIEVAL_DOCUMENT"
                )

                vectors.extend(batch_vectors)

            # Step 4: Build vector search index
            store = VectorStore()

            store.build(
                vectors,
                chunks
            )

        # Save processed document in session
        st.session_state.document_hash = current_hash
        st.session_state.document_name = uploaded_file.name
        st.session_state.chunks = chunks
        st.session_state.vector_store = store
        st.session_state.chat_history = []

        st.success(
            f"Successfully indexed {len(chunks)} chunks "
            f"from {len(pages)} pages!"
        )

    except Exception as exc:
        st.error(f"Could not process this PDF: {exc}")
        st.stop()


# Sidebar document information
with st.sidebar:

    if st.session_state.document_name:

        st.success(
            f"Loaded: {st.session_state.document_name}"
        )

        st.write(
            f"Indexed chunks: {len(st.session_state.chunks)}"
        )


# Display previous chat messages
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("View source passages"):

                for source in message["sources"]:

                    st.markdown(
                        f"**Page {source['page']} · {source['id']}**"
                    )

                    st.write(source["text"])


# Question input
question = st.chat_input(
    "Ask a question about this document..."
)


if question:

    # Display user question
    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)


    # Generate answer
    with st.chat_message("assistant"):

        try:

            with st.spinner("Searching the document..."):

                # Step 1: Generate question embedding
                engine = get_embedding_engine(EMBEDDING_MODEL)

                query_vector = engine.encode(
                    [question],
                    task_type="RETRIEVAL_QUERY"
                )

                # Step 2: Retrieve relevant passages
                retrieved = st.session_state.vector_store.search(
                    query_vector,
                    top_k=5,
                    min_score=float(
                        os.getenv("MIN_RETRIEVAL_SCORE", "0.30")
                    )
                )

            # Step 3: Generate answer using Gemini
            if not retrieved:

                answer = (
                    "Not found in document. "
                    "I couldn't find a sufficiently relevant passage "
                    "to answer this question."
                )

                sources = []

            else:

                with st.spinner("Generating your answer..."):

                    answer, sources = generate_answer(
                        question,
                        retrieved
                    )

            # Step 4: Display answer
            st.markdown(answer)

            # Step 5: Display source passages
            if sources:

                with st.expander(
                    "View source passages",
                    expanded=True
                ):

                    for source in sources:

                        st.markdown(
                            f"**Page {source['page']} · {source['id']}**"
                        )

                        st.write(source["text"])


            # Save assistant response
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })


        except NotFoundError as exc:

            answer = str(exc)

            st.warning(answer)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer,
                "sources": []
            })


        except Exception as exc:

            st.error(
                f"Something went wrong: {exc}"
            )
