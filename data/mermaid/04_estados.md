# Estados del Sistema

```mermaid
stateDiagram-v2
    [*] --> Inicio
    Inicio --> Cargando: Usuario corre build_index()
    Cargando --> Indexado: Documentos procesados
    Indexado --> Escuchando: Sistema listo
    Escuchando --> Procesando: Usuario hace pregunta
    Procesando --> Respondiendo: LLM genera respuesta
    Respondiendo --> Escuchando: Respuesta enviada
    Escuchando --> [*]
```
