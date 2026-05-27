mermaid
# Interacción entre Componentes

```mermaid
sequenceDiagram
    participant Usuario
    participant Streamlit
    participant RAGEngine
    participant ChromaDB
    participant LLM
    
    Usuario->>Streamlit: Pregunta
    Streamlit->>RAGEngine: ask_question()
    RAGEngine->>ChromaDB: Buscar documentos
    ChromaDB-->>RAGEngine: Documentos
    RAGEngine->>LLM: Contexto + Pregunta
    LLM-->>RAGEngine: Respuesta
    RAGEngine-->>Streamlit: Respuesta + Fuentes
    Streamlit-->>Usuario: Mostrar
```

