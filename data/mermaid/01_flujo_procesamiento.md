# Flujo de Procesamiento de Datos

```mermaid
flowchart TD
    A["Usuario"] -->|"Pregunta"| B["RAG Engine"]
    B -->|"Búsqueda"| C["Vector Store"]
    C -->|"Documentos"| D["LLM Mistral"]
    D -->|"Respuesta"| E["Usuario"]
    E -->|"Citas"| F["Fuentes"]
```

