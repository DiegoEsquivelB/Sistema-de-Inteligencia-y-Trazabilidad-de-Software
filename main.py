from app.rag.build_index import build_index
from app.rag.query_engine import ask_question

vectorstore = build_index()
chat_history = []

print("\nRAG MULTIFUENTE LISTO\n")

while True:

    question = input("\nPregunta: ")

    if question.lower() == "salir":
        break

    answer, docs = ask_question(vectorstore, question, chat_history=chat_history)

    print("\nRESPUESTA:\n")
    print(answer)

    chat_history.append({
        "role": "user",
        "content": question
    })
    chat_history.append({
        "role": "assistant",
        "content": answer
    })

    print("\nFUENTES:\n")

    for doc in docs:

        print(f"{doc.metadata}")
