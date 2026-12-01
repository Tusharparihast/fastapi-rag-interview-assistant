# RAG Interview Assistant

A document-based conversational RAG backend built with **FastAPI, Google Gemini, Qdrant, PostgreSQL, and Redis**.

Users can upload documents, ask questions about their contents, have multi-turn conversations, and book interviews through natural-language messages.

## Features

- Upload and process PDF and TXT documents.
- Choose between fixed-size and boundary-aware chunking.
- Generate embeddings and store them in Qdrant.
- Ask questions and receive context-based answers.
- Maintain conversation history using Redis.
- Collect and validate interview booking details.
- Confirm bookings and store them in PostgreSQL.

## How It Works

The application has three main workflows: document ingestion, conversational RAG, and interview booking.

```mermaid
flowchart TD
    A[User] --> B[FastAPI Application]

    B --> C[Document Upload]
    C --> D[Extract Text and Create Chunks]
    D --> E[Generate Gemini Embeddings]
    E --> F[(Qdrant)]
    C --> G[(PostgreSQL Metadata)]

    B --> H[Conversational RAG]
    H --> I[Load Chat History from Redis]
    I --> J[Generate Query Embedding]
    J --> F
    F --> K[Retrieve Relevant Chunks]
    K --> L[Gemini Generates Answer]
    L --> M[Answer with Sources]
    L --> I

    B --> N[Interview Booking]
    N --> O[Gemini Extracts Booking Details]
    O --> P[(Redis Booking Draft)]
    P --> Q[Validate and Request Confirmation]
    Q --> R[(PostgreSQL Confirmed Booking)]
```

### 1. Document Ingestion

Users upload PDF or TXT files and select a chunking strategy. The application extracts the text, splits it into chunks, generates embeddings using Gemini, and stores the vectors in Qdrant. Document and chunk metadata are stored in PostgreSQL.

### 2. Conversational RAG

Users ask questions about uploaded documents. The application retrieves relevant chunks from Qdrant and passes them to Gemini to generate grounded answers. Redis maintains conversation history so follow-up questions can use previous context.

### 3. Interview Booking

Users provide booking details through natural-language messages. Gemini extracts the candidate's name, email, interview date, and time. The application collects missing information, validates the details, requests confirmation, and stores confirmed bookings in PostgreSQL.

## Technology Stack

| Technology    | Purpose                              |
| ------------- | ------------------------------------ |
| FastAPI       | REST API development                 |
| Google Gemini | Embeddings and text generation       |
| Qdrant        | Vector storage and similarity search |
| PostgreSQL    | Persistent application data          |
| SQLAlchemy    | Database ORM                         |
| Redis         | Conversation and booking memory      |
| PyMuPDF       | PDF text extraction                  |
| Pydantic      | Data validation                      |
| pytest        | Automated testing                    |
| Docker        | Local infrastructure                 |

## Project Structure

```text
app/
├── api/routes/       # API endpoints
├── core/             # Application configuration
├── db/               # Database and Redis setup
│   └── models/       # SQLAlchemy models
├── schemas/          # Pydantic schemas
└── services/         # Core business logic
    ├── extraction.py
    ├── chunking.py
    ├── embeddings.py
    ├── vector_store.py
    ├── ingestion.py
    ├── generation.py
    ├── rag.py
    ├── memory.py
    └── booking.py

tests/
├── unit/
└── integration/

requirements.txt
README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Tusharparihast/fastapi-rag-interview-assistant.git

cd fastapi-rag-interview-assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Start the Required Services

Run PostgreSQL, Qdrant, and Redis using Docker:

```bash
docker run -d --name rag-postgres -p 127.0.0.1:5432:5432 -e POSTGRES_USER=rag_user -e POSTGRES_PASSWORD=your_password -e POSTGRES_DB=rag_assistant -v postgres_data:/var/lib/postgresql/data postgres:17
```

```bash
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

```bash
docker run -d --name rag-redis -p 127.0.0.1:6379:6379 -v redis_data:/data redis:7-alpine redis-server --appendonly yes
```

Use the same PostgreSQL password in your database connection URL.

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql+psycopg://rag_user:your_password@localhost:5432/rag_assistant

REDIS_URL=redis://localhost:6379/0

GENERATION_MODEL=gemini-3.5-flash-lite
```

### 5. Initialize the Database

```bash
python -m app.db.init_db
```

### 6. Run the Application

```bash
uvicorn app.main:app --reload
```

API base URL: `http://127.0.0.1:8000`

Interactive API documentation: `http://127.0.0.1:8000/docs`

## API Usage

| Method | Endpoint             | Description               |
| ------ | -------------------- | ------------------------- |
| GET    | `/`                  | API status                |
| GET    | `/health`            | Health check              |
| POST   | `/api/v1/documents/` | Upload a document         |
| POST   | `/api/v1/chat/`      | Ask questions             |
| POST   | `/api/v1/bookings/`  | Manage interview bookings |

### Upload a Document

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/documents/" \
  -F "file=@resume.pdf" \
  -F "strategy=recursive" \
  -F "chunk_size=1000" \
  -F "overlap=200"
```

Available strategies: `fixed` and `recursive`.

### Ask Questions

**POST** `/api/v1/chat/`

```json
{
  "session_id": "session-001",
  "question": "Which projects did the applicant build?",
  "document_id": "1"
}
```

The `document_id` is optional. When provided, retrieval is restricted to that document.

The response contains the generated answer and retrieved source chunks.

Reuse the same `session_id` to maintain conversation context.

### Book an Interview

**POST** `/api/v1/bookings/`

```json
{
  "session_id": "booking-001",
  "message": "My name is Alex Johnson, my email is alex@example.com, and I want an interview on December 5, 2026, at 11 AM."
}
```

The assistant collects any missing details and asks for confirmation before saving the booking.

Send the confirmation using the same session:

```json
{
  "session_id": "booking-001",
  "message": "Yes, confirm the booking."
}
```

## Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

Run only unit tests:

```bash
python -m pytest tests/unit/ -v
```

Run only integration tests:

```bash
python -m pytest tests/integration/ -v
```

---

**Note:** This project implements a custom RAG pipeline and does not rely on a prebuilt retrieval chain.
