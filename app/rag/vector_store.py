from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

from app.config import EMBEDDING_MODEL, VECTORDB_DIR


def create_vector_store(chunks):

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL
    )

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTORDB_DIR
    )

    return vectorstore
