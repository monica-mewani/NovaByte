from app.rag.vectorstore import get_vectorstore


def retrieve_context(query: str, k: int = 4):

    vectorstore = get_vectorstore()

    results = vectorstore.similarity_search_with_score(query, k=k)

    context_chunks = []
    citations = []

    for doc, score in results:
        context_chunks.append(doc.page_content)

        citations.append({
            "source": doc.metadata.get("source"),
            "score": score
        })

    return {
        "context": "\n".join(context_chunks),
        "citations": citations
    }