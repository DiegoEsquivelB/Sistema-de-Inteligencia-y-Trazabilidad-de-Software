from langchain_community.vectorstores import Chroma

from app.config import VECTORDB_DIR
from app.rag.embeddings import create_embeddings


def create_vector_store(chunks):

    embeddings = create_embeddings()

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTORDB_DIR
    )

    return vectorstore
