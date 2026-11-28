import os
from pathlib import Path

from azure.ai.evaluation import (
    CoherenceEvaluator,
    GroundednessEvaluator,
    OpenAIModelConfiguration,
    RelevanceEvaluator,
)
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone

# Cargar variables de entorno desde .env
load_dotenv()

AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
AZURE_OPENAI_API_BASE = os.getenv("AZURE_OPENAI_API_BASE", "").strip().rstrip("/") + "/"
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")
AZURE_OPENAI_CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1-mini")
EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", "3072"))

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "").strip()
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "khipus-unit3-3072")
PINECONE_NAMESPACE = os.getenv("PINECONE_NAMESPACE", "catalogo-comercial")

app = Flask(__name__)

# 1. Inicializar embeddings y conexión al índice de Pinecone
embeddings = OpenAIEmbeddings(
    model=AZURE_OPENAI_EMBEDDING_DEPLOYMENT,
    api_key=AZURE_OPENAI_API_KEY,
    base_url=AZURE_OPENAI_API_BASE,
    dimensions=EMBEDDING_DIMENSIONS,
    check_embedding_ctx_length=False,
    chunk_size=32,
    request_timeout=60,
    max_retries=2,
)

pc = Pinecone(api_key=PINECONE_API_KEY)
index_description = pc.describe_index(PINECONE_INDEX_NAME)
pinecone_index = pc.Index(host=index_description.host)

vectorstore = PineconeVectorStore(
    index=pinecone_index,
    embedding=embeddings,
    namespace=PINECONE_NAMESPACE,
)

# 2. Inicializar modelos de chat (precisión estricta para RAG y ligera creatividad controlada para marketing)
llm_rag = ChatOpenAI(
    model=AZURE_OPENAI_CHAT_DEPLOYMENT,
    api_key=AZURE_OPENAI_API_KEY,
    base_url=AZURE_OPENAI_API_BASE,
    temperature=0,
    max_completion_tokens=800,
    timeout=60,
    max_retries=2,
)

llm_creative = ChatOpenAI(
    model=AZURE_OPENAI_CHAT_DEPLOYMENT,
    api_key=AZURE_OPENAI_API_KEY,
    base_url=AZURE_OPENAI_API_BASE,
    temperature=0.3,
    max_completion_tokens=800,
    timeout=60,
    max_retries=2,
)

# 3. Configurar el modelo evaluador (Azure AI Evaluation SDK)
eval_model_config = OpenAIModelConfiguration(
    type="openai",
    api_key=AZURE_OPENAI_API_KEY,
    base_url=AZURE_OPENAI_API_BASE,
    model=AZURE_OPENAI_CHAT_DEPLOYMENT,
)

groundedness_eval = GroundednessEvaluator(eval_model_config)
relevance_eval = RelevanceEvaluator(eval_model_config)
coherence_eval = CoherenceEvaluator(eval_model_config)

# 4. Prompts especializados según el modo elegido en la interfaz
SYSTEM_PROMPTS = {
    "consulta": (
        "Eres ComercialGuard AI, un asistente comercial experto de Alimentos del Oriente S.A. (NutriCrisp). "
        "Responde en español usando ÚNICAMENTE los fragmentos recuperados del catálogo oficial. "
        "Si el catálogo no contiene el dato exacto, indica claramente que esa información no figura en el documento. "
        "Nunca inventes precios, ingredientes, descuentos ni políticas. "
        "Cita siempre la fuente y el número de página al final de tu respuesta."
    ),
    "redes": (
        "Eres ComercialGuard AI en modo Generador de Contenido para Redes Sociales. "
        "Redacta una publicación atractiva en español (lista para Instagram, Facebook o WhatsApp Business) "
        "con llamado a la acción y emojis moderados, utilizando ÚNICAMENTE los productos, atributos nutricionales, "
        "precios o promociones reales presentes en los fragmentos recuperados. "
        "Está estrictamente prohibido inventar beneficios nutricionales, descuentos o condiciones que no estén en el catálogo. "
        "Al final, añade una nota breve citando la página del catálogo utilizada."
    ),
    "correo": (
        "Eres ComercialGuard AI en modo Redactor de Correos Comerciales B2B. "
        "Redacta un correo profesional en español (incluyendo Asunto y Cuerpo) dirigido a un cliente mayorista "
        "basándote EXCLUSIVAMENTE en los fragmentos recuperados del catálogo. "
        "Respeta con exactitud los SKUs, precios por caja, pedidos mínimos, descuentos y plazos de entrega del documento. "
        "No inventes datos faltantes e incluye la referencia de página al pie."
    ),
    "resumen": (
        "Eres ComercialGuard AI en modo Resumen Ejecutivo. "
        "Sintetiza de forma clara y estructurada en español los puntos clave solicitados usando SOLO "
        "la información de los fragmentos recuperados del catálogo, citando las páginas de origen."
    ),
}


def format_documents(retrieved_docs):
    blocks = []
    sources = []
    for doc in retrieved_docs:
        source_name = Path(doc.metadata.get("source", "catalogo_comercial.pdf")).name
        page_num = int(doc.metadata.get("page", 0)) + 1
        blocks.append(f"[{source_name}, pág. {page_num}]\n{doc.page_content}")
        ref = f"{source_name} (Pág. {page_num})"
        if ref not in sources:
            sources.append(ref)
    return "\n\n".join(blocks), sources


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()
    mode = data.get("mode", "consulta").strip()

    if not query:
        return jsonify({"error": "Por favor escribe una consulta o solicitud."}), 400

    if mode not in SYSTEM_PROMPTS:
        mode = "consulta"

    try:
        retrieved_docs = vectorstore.similarity_search(query, k=4, namespace=PINECONE_NAMESPACE)
        if not retrieved_docs:
            return jsonify({
                "answer": "No se encontraron fragmentos relevantes en el catálogo indexado.",
                "context": "",
                "sources": [],
            })

        context_text, sources = format_documents(retrieved_docs)
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPTS[mode]),
            ("human", "Solicitud del usuario: {question}\n\nFragmentos del catálogo:\n{context}"),
        ])

        active_llm = llm_rag if mode in ("consulta", "resumen") else llm_creative
        chain = prompt | active_llm | StrOutputParser()
        answer = chain.invoke({"context": context_text, "question": query})

        return jsonify({
            "answer": answer,
            "context": context_text,
            "sources": sources,
            "mode": mode,
        })
    except Exception as exc:
        return jsonify({"error": f"Error al procesar la consulta: {str(exc)}"}), 500


@app.route("/api/evaluate", methods=["POST"])
def evaluate():
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()
    response_text = data.get("response", "").strip()
    context_text = data.get("context", "").strip()

    if not query or not response_text or not context_text:
        return jsonify({"error": "Faltan datos para ejecutar la auditoría de IA."}), 400

    try:
        g_res = groundedness_eval(query=query, response=response_text, context=context_text)
        r_res = relevance_eval(query=query, response=response_text)
        c_res = coherence_eval(query=query, response=response_text)

        return jsonify({
            "groundedness": {
                "score": g_res.get("groundedness", g_res.get("gpt_groundedness", "N/A")),
                "reason": g_res.get("groundedness_reason", "Evaluación completada."),
            },
            "relevance": {
                "score": r_res.get("relevance", r_res.get("gpt_relevance", "N/A")),
                "reason": r_res.get("relevance_reason", "Evaluación completada."),
            },
            "coherence": {
                "score": c_res.get("coherence", c_res.get("gpt_coherence", "N/A")),
                "reason": c_res.get("coherence_reason", "Evaluación completada."),
            },
        })
    except Exception as exc:
        return jsonify({"error": f"Error durante la auditoría: {str(exc)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)