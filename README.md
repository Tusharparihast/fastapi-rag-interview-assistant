# RAG Interview Assistant

A document-based conversational Retrieval-Augmented Generation (RAG) backend built with **FastAPI, Google Gemini, Qdrant, PostgreSQL, and Redis**.

The application allows users to upload PDF and TXT documents, ask context-aware questions about their contents, maintain multi-turn conversations, and schedule interviews through an LLM-assisted booking workflow.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
  - [Document Ingestion](#1-document-ingestion)
  - [Conversational RAG](#2-conversational-rag)
  - [Interview Booking](#3-interview-booking)
- [Installation and Setup](#installation-and-setup)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Implementation Decisions](#implementation-decisions)
- [Current Limitations](#current-limitations)

---

## Overview

The RAG Interview Assistant is designed to answer questions using information contained in uploaded documents rather than relying solely on a language model's general knowledge.

It implements a custom RAG pipeline that retrieves relevant document chunks from Qdrant and provides them as context to Google Gemini before generating an answer.

The application also supports:

- Multi-turn conversations using Redis-backed session memory.
- Follow-up question contextualization.
- Source references identifying the retrieved document chunks.
- LLM-assisted extraction of interview booking information.
- Booking confirmation and cancellation.
- Persistent interview booking records in PostgreSQL.

## Features

### Document Processing
- Upload PDF and TXT documents.
- Extract text from uploaded files.
- Choose between fixed-size and boundary-aware chunking.
- Generate embeddings using Google's embedding model.
- Store document vectors in Qdrant.
- Store document and chunk metadata in PostgreSQL.

### Conversational RAG
- Ask questions about uploaded documents.
- Retrieve relevant chunks using vector similarity search.
- Support document-specific retrieval.
- Maintain conversation history using Redis.
- Contextualize follow-up questions.
- Generate answers grounded in retrieved document content.
- Return source chunk information with answers.

### Interview Booking
- Extract candidate information from natural-language messages.
- Collect candidate name, email, interview date, and interview time.
- Retain incomplete booking details in Redis.
- Validate extracted information using Pydantic.
- Request confirmation before creating a booking.
- Store confirmed bookings in PostgreSQL.
- Handle booking cancellation and repeated confirmation requests.

---

## Architecture

The application separates document processing, retrieval, generation, conversation memory, and booking responsibilities into dedicated modules.

### High-Level Architecture

```mermaid
flowchart TD
    U[Client / API Consumer]

    U --> API[FastAPI Application]

    API --> DOC[Document Ingestion API]
    API --> CHAT[Conversational RAG API]
    API --> BOOK[Interview Booking API]

    DOC --> EXT[Text Extraction]
    EXT --> CHUNK[Text Chunking]
    CHUNK --> EMB[Gemini Embeddings]
    EMB --> QDRANT[(Qdrant Vector Database)]
    DOC --> PG[(PostgreSQL)]

    CHAT --> REDIS[(Redis Conversation Memory)]
    CHAT --> EMB2[Gemini Query Embeddings]
    EMB2 --> QDRANT
    QDRANT --> RET[Relevant Context Retrieval]
    RET --> GEN[Gemini Answer Generation]
    GEN --> CHAT

    BOOK --> REDIS
    BOOK --> EXTRACT[Gemini Booking Information Extraction]
    EXTRACT --> VALIDATE[Pydantic Validation]
    VALIDATE --> CONFIRM[Booking Confirmation]
    CONFIRM --> PG
```

### Data Storage Responsibilities

| Component | Responsibility |
|---|---|
| PostgreSQL | Persistent document metadata, chunk metadata, and interview bookings |
| Qdrant | Document chunk embeddings and associated payloads |
| Redis | Conversation history, temporary booking drafts, and booking status |
| Google Gemini | Embedding generation, question contextualization, answer generation, and booking information extraction |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming language |
| FastAPI | REST API framework |
| Pydantic v2 | Request validation and response schemas |
| SQLAlchemy | Database ORM |
| PostgreSQL | Relational database |
| Qdrant | Vector database |
| Redis | Conversation and temporary booking memory |
| Google Gemini | LLM generation and embeddings |
| PyMuPDF | PDF text extraction |
| pytest | Automated testing |
| Docker | Running database services locally |

### AI Models

| Model | Purpose |
|---|---|
| `gemini-embedding-001` | Document and query embeddings |
| `gemini-3.8-flash` | Text generation and information extraction by default |

The generation model can be overridden through the `GENERATION_MODEL` environment variable.

---

## Project Structure

```text
fastapi-rag-interview-assistant/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   └── routes/
│   │       ├── health.py
│   │       ├── documents.py
│   │       ├── chat.py
│   │       └── booking.py
│   │
│   ├── core/
│   │   └── config.py
│   │
│   ├── db/
│   │   ├── init_db.py
│   │   ├── session.py
│   │   ├── redis.py
│   │   │
│   │   └── models/
│   │       ├── document.py
│   │       ├── document_chunk.py
│   │       └── interview_booking.py
│   │
│   ├── schemas/
│   │   ├── document.py
│   │   ├── chat.py
│   │   └── booking.py
│   │
│   └── services/
│       ├── extraction.py
│       ├── chunking.py
│       ├── embeddings.py
│       ├── vector_store.py
│       ├── ingestion.py
│       ├── generation.py
│       ├── rag.py
│       ├── memory.py
│       └── booking.py
│
├── tests/
│   ├── unit/
│   │   ├── test_booking.py
│   │   ├── test_chunking.py
│   │   ├── test_embeddings.py
│   │   ├── test_extraction.py
│   │   ├── test_ingestion.py
│   │   └── test_memory.py
│   │
│   └── integration/
│       ├── test_database.py
│       └── test_vector_store.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

### Main Modules

**`app/api/routes/`**

Defines the REST API endpoints for health checks, document uploads, conversational RAG, and interview booking.

**`app/core/config.py`**

Loads environment variables and defines application configuration, including Gemini models, Qdrant settings, database connection settings, and Redis URL.

**`app/db/`**

Contains SQLAlchemy database configuration, Redis client configuration, database initialization, and relational database models.

**`app/schemas/`**

Defines Pydantic request and response models for API validation and serialization.

**`app/services/`**

Contains the core application logic:

- `extraction.py`: Extracts text from PDF and TXT files.
- `chunking.py`: Implements the two chunking strategies.
- `embeddings.py`: Generates vector embeddings.
- `vector_store.py`: Handles Qdrant collection operations and similarity search.
- `ingestion.py`: Coordinates document ingestion and metadata persistence.
- `generation.py`: Handles Gemini generation and structured information extraction.
- `rag.py`: Implements the custom retrieval-augmented generation pipeline.
- `memory.py`: Manages Redis conversation history and temporary booking state.
- `booking.py`: Implements booking information collection, validation, confirmation, and persistence.

---

## How It Works

### 1. Document Ingestion

The document ingestion pipeline converts uploaded documents into searchable vector representations.

```mermaid
flowchart TD
    A[Upload PDF / TXT] --> B[Validate File]
    B --> C[Extract Text]
    C --> D{Chunking Strategy}
    D --> E[Fixed-Size Chunking]
    D --> F[Boundary-Aware Chunking]
    E --> G[Generate Embeddings]
    F --> G
    G --> H[Store Vectors in Qdrant]
    G --> I[Store Metadata in PostgreSQL]
    H --> J[Document Available for Retrieval]
    I --> J
```

#### Text Extraction

The application supports:

- PDF extraction using PyMuPDF.
- TXT extraction using Python's file handling capabilities.

Unsupported file formats and empty extracted content are rejected.

#### Chunking Strategies

The application supports two strategies:

**Fixed-Size Chunking**

Splits extracted text into character-based windows of a configured size, with an optional overlap between consecutive chunks.

For example, with a chunk size of 1,000 characters and an overlap of 200 characters, consecutive chunks share 200 characters.

**Boundary-Aware Chunking**

Splits text using available text boundaries, prioritizing paragraph, line, sentence, and word separators while respecting the configured character limit.

This approach attempts to preserve meaningful text boundaries instead of splitting at arbitrary character positions.

#### Embedding Generation

Each chunk is converted into a vector embedding using Google's `gemini-embedding-001` model.

The configured embedding dimension is 3,072.

#### Storage

The application stores:

- Chunk vectors and their text payloads in Qdrant.
- Document metadata and chunk metadata in PostgreSQL.

The Qdrant collection is named `document_chunks` and uses cosine similarity.

---

### 2. Conversational RAG

The conversational RAG pipeline retrieves relevant document content before generating an answer.

```mermaid
flowchart TD
    A[User Question] --> B[Load Redis Chat History]
    B --> C[Contextualize Follow-Up Question]
    C --> D[Generate Query Embedding]
    D --> E[Search Qdrant]
    E --> F[Retrieve Relevant Chunks]
    F --> G[Build Context]
    G --> H[Generate Grounded Answer]
    H --> I[Save Conversation to Redis]
    I --> J[Return Answer and Sources]
```

#### Step-by-Step Process

1. The API receives a question, session ID, and optional document ID.
2. Previous conversation messages are retrieved from Redis.
3. The question is contextualized using the conversation history so that follow-up questions can be understood independently.
4. An embedding is generated for the contextualized question.
5. Qdrant performs similarity search to retrieve relevant document chunks.
6. If a document ID is supplied, retrieval is restricted to that document.
7. Retrieved chunks are combined into context.
8. Gemini generates an answer using the retrieved context.
9. The original user question and generated answer are saved in Redis.
10. The API returns the answer along with source information.

The generation prompt instructs the model to answer using the provided document context and avoid inventing unsupported information.

If no relevant chunks are retrieved, the application returns a message indicating that the uploaded documents do not contain relevant information.

#### Source Information

The response includes the document ID, chunk index, and similarity score for retrieved chunks.

This helps identify which document sections contributed to the generated answer.

---

### 3. Interview Booking

The booking workflow collects interview details through natural-language messages.

```mermaid
flowchart TD
    A[Booking Message] --> B[Load Existing Redis Draft]
    B --> C[Gemini Extracts Booking Details]
    C --> D[Merge Extracted Details]
    D --> E[Check Missing Fields]
    E -->|Missing Information| F[Ask Candidate for Missing Details]
    F --> A
    E -->|All Fields Available| G[Pydantic Validation]
    G --> H[Show Booking Summary]
    H --> I{Confirmation}
    I -->|Yes| J[Save Booking to PostgreSQL]
    I -->|No| K[Cancel Booking Draft]
    J --> L[Clear Draft and Update Status]
    K --> L
```

#### Required Information

The booking workflow collects:

| Field | Description |
|---|---|
| `candidate_name` | Candidate's full name |
| `candidate_email` | Candidate's email address |
| `interview_date` | Interview date |
| `interview_time` | Interview time |

#### Booking Process

1. The candidate sends a natural-language booking message.
2. Gemini extracts any available booking information.
3. Extracted information is merged with the existing Redis booking draft.
4. Missing fields are identified.
5. The API asks the candidate for the missing information.
6. Once all fields are available, Pydantic validates the information.
7. The application presents a booking summary and requests confirmation.
8. On confirmation, the booking is stored in PostgreSQL.
9. The temporary booking draft is cleared and its status is updated.

If the candidate declines, the draft is cancelled.

Redis stores temporary booking information and status, while PostgreSQL stores confirmed booking records.

---

## Installation and Setup

### Prerequisites

Install the following before running the application:

- Python 3.12
- Docker Desktop
- Git
- A Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/Tusharparihast/fastapi-rag-interview-assistant.git

cd fastapi-rag-interview-assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Add the required configuration:

```env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql+psycopg://rag_user:your_password@localhost:5432/rag_assistant

REDIS_URL=redis://localhost:6379/0

GENERATION_MODEL=gemini-3.8-flash
```

Do not commit the `.env` file or expose API keys and database credentials.

### 5. Start Infrastructure Services

The application requires PostgreSQL, Qdrant, and Redis.

The following Docker commands create local development containers.

**PostgreSQL**

```bash
docker run -d \
  --name rag-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=rag_user \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=rag_assistant \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:17
```

**Qdrant**

```bash
docker run -d \
  --name qdrant \
  -p 6333:6333 \
  -p 6334:6334 \
  qdrant/qdrant
```

**Redis**

```bash
docker run -d \
  --name rag-redis \
  -p 127.0.0.1:6379:6379 \
  -v redis_data:/data \
  redis:7-alpine \
  redis-server --appendonly yes
```

Make sure the database credentials match the `DATABASE_URL` in your `.env` file.

Check the running containers:

```bash
docker ps
```

Check Redis connectivity:

```bash
docker exec rag-redis redis-cli ping
```

Expected output:

```text
PONG
```

Qdrant is accessible at:

```text
http://localhost:6333
```

### 6. Initialize the Database

Initialize the SQLAlchemy database tables using the project's database initialization module.

The application uses PostgreSQL tables for:

- `documents`
- `document_chunks`
- `interview_bookings`

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini API key | Required |
| `DATABASE_URL` | PostgreSQL connection URL | No default |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `GENERATION_MODEL` | Gemini generation model | `gemini-3.8-flash` |

The embedding model, embedding dimension, Qdrant URL, and collection name are currently defined directly in `app/core/config.py`.

---

## Running the Application

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Interactive API Documentation

FastAPI automatically provides Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Alternative API documentation:

```text
http://127.0.0.1:8000/redoc
```

---

## API Documentation

The application exposes the following REST endpoints.

### 1. Health Check

**GET** `/`

Checks whether the API is running.

Example response:

```json
{
  "message": "RAG Interview Assistant API is running."
}
```

**GET** `/health`

Example response:

```json
{
  "status": "healthy"
}
```

### 2. Document Upload

**POST** `/api/v1/documents/`

Uploads and processes a PDF or TXT document.

**Content-Type:** `multipart/form-data`

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file` | File | Yes | PDF or TXT document |
| `strategy` | String | Yes | `fixed` or `recursive` |
| `chunk_size` | Integer | No | Maximum chunk size; default `1000` |
| `overlap` | Integer | No | Chunk overlap; default `200` |

Example using cURL:

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/documents/" \
  -F "file=@sample.pdf" \
  -F "strategy=recursive" \
  -F "chunk_size=1000" \
  -F "overlap=200"
```

Successful uploads return HTTP `201 Created` with document information.

Unsupported formats and invalid chunk parameters return HTTP `400`.

### 3. Conversational RAG

**POST** `/api/v1/chat/`

Submits a question about uploaded documents.

**Request Body:**

```json
{
  "session_id": "candidate-session-001",
  "question": "Which object detection project did the applicant build?",
  "document_id": "3"
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `session_id` | String | Yes | Conversation session identifier |
| `question` | String | Yes | User's question |
| `document_id` | String or null | No | Restricts retrieval to a specific document |

**Example Response:**

```json
{
  "answer": "The applicant built a Traffic Sign Detection System using a YOLO-based object detection model.",
  "sources": [
    {
      "document_id": "3",
      "chunk_index": 1,
      "score": 0.72
    }
  ]
}
```

The actual response can contain multiple source chunks.

Use the same `session_id` across requests to maintain conversation history and support follow-up questions.

### 4. Interview Booking

**POST** `/api/v1/bookings/`

Collects and confirms interview booking information.

**Request Body:**

```json
{
  "session_id": "candidate-session-001",
  "message": "I am Alex Johnson. My email is alex@example.com. I would like an interview on December 5, 2026, at 11 AM."
}
```

The API extracts the available information and asks for missing fields if necessary.

Once all details have been collected, it presents a confirmation summary.

A subsequent request can confirm the booking:

```json
{
  "session_id": "candidate-session-001",
  "message": "Yes, confirm the booking."
}
```

A successful confirmation returns a response similar to:

```json
{
  "message": "Thank you! Your interview has been booked for 2026-12-05 at 11:00:00.",
  "booking": {
    "candidate_name": "Alex Johnson",
    "candidate_email": "alex@example.com",
    "interview_date": "2026-12-05",
    "interview_time": "11:00:00"
  },
  "status": "confirmed"
}
```

Booking status is maintained in Redis, while confirmed booking details are persisted in PostgreSQL.

---

## Testing

The project uses pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run unit tests:

```bash
python -m pytest tests/unit/ -v
```

Run integration tests:

```bash
python -m pytest tests/integration/ -v
```

The test suite covers:

- Text extraction.
- Chunking strategies.
- Embedding functionality.
- Document ingestion.
- Database operations.
- Vector store operations.
- Redis memory operations.
- Booking information merging and validation.
- Booking confirmation and cancellation.

---

## Implementation Decisions

### Custom RAG Pipeline

The retrieval and generation workflow is implemented explicitly rather than delegating the entire process to a prebuilt retrieval chain.

This provides control over:

- Conversation contextualization.
- Embedding generation.
- Vector retrieval.
- Context construction.
- Grounded answer generation.
- Source information returned to the client.

### Separate Vector and Relational Storage

Qdrant stores high-dimensional embeddings and their associated text payloads, while PostgreSQL stores structured application metadata.

This separation allows each database to serve its intended purpose.

### Redis for Conversation State

Redis is used for short-lived conversational state instead of storing every interaction as a relational database record.

The current memory implementation retains a limited conversation history and applies a 24-hour TTL to chat and booking state.

### LLM-Assisted Booking with Application Validation

Gemini extracts booking details from natural-language messages. The application then validates the extracted values using Pydantic before persisting a confirmed booking.

This keeps information extraction flexible while retaining structured validation in the backend.

### Modular Service Design

Business logic is separated from API route handlers.

Routes handle HTTP requests and responses, schemas validate data, database modules manage persistence, and service modules implement the core workflows.

This makes the application easier to test, maintain, and extend.

---

## Current Limitations

- The application does not currently provide user authentication or authorization.
- Interview bookings are stored, but external calendar integration and automated availability checking are not implemented.
- Conversation and temporary booking state expire according to Redis TTL settings.
- The application currently uses locally configured infrastructure URLs.
- The booking workflow is session-based; a cancelled session is not reused to begin another booking.

---

## License

This project was developed as a backend RAG and interview-booking assistant implementation.