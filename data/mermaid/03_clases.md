# Estructura de Clases del Sistema

```mermaid
classDiagram
    class Document {
        String page_content
        Dict metadata
    }
    
    class RAGEngine {
        ask_question()
        retrieve_documents()
    }
    
    class VectorStore {
        similarity_search()
        add_documents()
        persist()
    }
    
    RAGEngine --> Document
    RAGEngine --> VectorStore
```
