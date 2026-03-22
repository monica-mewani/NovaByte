import os
from datetime import datetime
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.vectorstore import get_vectorstore


BASE_DIR = Path(__file__).resolve().parent.parent.parent
KB_PATH = BASE_DIR / "knowledge_base"


def load_documents():
    loader = DirectoryLoader(
        str(KB_PATH),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )

    return loader.load()


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = []

    for doc in documents:

        split = splitter.split_documents([doc])

        for chunk in split:
            chunk.metadata["source"] = doc.metadata.get(
                "source",
                os.path.basename(doc.metadata.get("source", "internal_doc"))
            )

            chunk.metadata["ingested_at"] = datetime.utcnow().isoformat()

            chunks.append(chunk)

    return chunks


def ingest_knowledge_base():

    print("Loading documents...")

    documents = load_documents()

    print("Splitting documents...")

    chunks = split_documents(documents)

    print("Total chunks:", len(chunks))

    vectorstore = get_vectorstore()

    print("Storing embeddings...")

    vectorstore.add_documents(chunks)

    try:
        vectorstore.persist()
    except:
        pass

    print("Knowledge base ingestion complete")


if __name__ == "__main__":
    ingest_knowledge_base()