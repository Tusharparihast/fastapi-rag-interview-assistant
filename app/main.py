
from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.documents import router as documents_router
from app.api.routes.chat import router as chat_router
from app.api.routes.booking import router as bookings_router

app = FastAPI(
    title = "RAG Interview Assistant",
    description = "A document-based conversational RAG system with interview booking.",
    version = "1.0.0",
)

app.include_router(health_router)

app.include_router(
    documents_router,
    prefix = "/api/v1/documents",
    tags = ["Documents"],
)

app.include_router(
    chat_router,
    prefix="/api/v1/chat",
    tags=["Chat"],
)

app.include_router(
    bookings_router,
    prefix="/api/v1/bookings",
    tags=["Bookings"],
)