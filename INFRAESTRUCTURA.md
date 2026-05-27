# Infraestructura Docker/Kubernetes

El proyecto incluye archivos de infraestructura para demostrar que el sistema RAG puede analizar despliegues y configuraciones tecnicas.

## Archivos agregados

- `Dockerfile`: define la imagen de la aplicacion Streamlit.
- `docker-compose.yaml`: expone la interfaz en el puerto `8501`, monta `data/` y `vectordb/`, y configura variables de entorno.
- `k8s/deployment.yaml`: manifiesto Kubernetes con el contenedor, variables, puerto y volumenes.
- `k8s/service.yaml`: servicio Kubernetes tipo `NodePort` que publica el puerto `8501`.

## Preguntas de demostracion

```text
Que puerto expone la aplicacion segun Docker?
```

```text
Que variables de entorno usa el Deployment de Kubernetes?
```

```text
Como se montan los datos en docker-compose?
```

Estos archivos son detectados por `app/ingest/infra_ingest.py` y se indexan desde `app/rag/build_index.py`.
