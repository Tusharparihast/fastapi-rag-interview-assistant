from app.services.embeddings import embed_query
from app.services.vector_store import search_chunks
from app.services.generation import (
    generate_answer,
    contextualize_question,
)
from app.services.memory import (
    get_chat_history,
    save_message,
)


def answer_question(
    question: str,
    session_id: str,
    document_id: str | None = None,
    top_k: int = 5,
) -> dict:
    """Answer a question using document retrieval and conversation memory."""

    if not question.strip():
        raise ValueError("Question must not be empty.")

    # 1. Load previous conversation messages.
    history = get_chat_history(session_id)

    # 2. Convert follow-up questions into standalone questions.
    standalone_question = contextualize_question(question, history)

    # 3. Generate the query embedding.
    query_embedding = embed_query(standalone_question)

    # 4. Retrieve relevant document chunks.
    retrieved_chunks = search_chunks(
        query_embedding=query_embedding,
        limit=top_k,
        document_id=document_id,
    )

    # 5. Generate an answer using retrieved context.
    if not retrieved_chunks:
        answer = (
            "I couldn't find relevant information "
            "in the uploaded documents."
        )
        sources = []
    else:
        context = "\n\n".join(
            f"[Source {index + 1}]\n{chunk['text']}"
            for index, chunk in enumerate(retrieved_chunks)
        )

        answer = generate_answer(
            question=standalone_question,
            context=context,
        )

        sources = [
            {
                "document_id": chunk["document_id"],
                "chunk_index": chunk["chunk_index"],
                "score": chunk["score"],
            }
            for chunk in retrieved_chunks
        ]

    # 6. Save the original conversation in Redis.
    save_message(session_id, "user", question)
    save_message(session_id, "assistant", answer)

    return {
        "answer": answer,
        "sources": sources,
    }