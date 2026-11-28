import os
from hashlib import sha256
from pathlib import Path
from time import monotonic, sleep

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone, ServerlessSpec

# Cargar variables de entorno desde .env
load_dotenv()

AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
AZURE_OPENAI_API_BASE = os.getenv("AZURE_OPENAI_API_BASE", "").strip().rstrip("/") + "/"
AZURE_OPENAI_EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")
EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", "3072"))

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "").strip()
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "khipus-unit3-3072")
PINECONE_NAMESPACE = os.getenv("PINECONE_NAMESPACE", "catalogo-comercial")

PDF_PATH = Path("docs") / "catalogo_comercial.pdf"


def ingest_pdf():
    if not PDF_PATH.is_file():
        raise FileNotFoundError(f"No se encontró el archivo: {PDF_PATH}")

    print(f"1. Leyendo documento: {PDF_PATH}...")
    loader = PyPDFLoader(str(PDF_PATH))
    raw_docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = [doc for doc in splitter.split_documents(raw_docs) if doc.page_content.strip()]
    print(f"   Fragmentos generados: {len(docs)}")

    print("2. Inicializando embeddings de Azure OpenAI...")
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

    print(f"3. Conectando con el índice de Pinecone '{PINECONE_INDEX_NAME}'...")
    pc = Pinecone(api_key=PINECONE_API_KEY)
    if not pc.has_index(PINECONE_INDEX_NAME):
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=EMBEDDING_DIMENSIONS,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )

    deadline = monotonic() + 60
    while True:
        description = pc.describe_index(PINECONE_INDEX_NAME)
        if description.status["ready"]:
            break
        if monotonic() >= deadline:
            raise TimeoutError("Pinecone aún está preparando el índice. Intenta de nuevo.")
        sleep(2)

    index = pc.Index(host=description.host)

    print(f"4. Subiendo vectores al namespace '{PINECONE_NAMESPACE}'...")
    doc_ids = [
        sha256(f"{doc.metadata.get('page', 0)}-{doc.page_content}".encode("utf-8")).hexdigest()
        for doc in docs
    ]

    vectorstore = PineconeVectorStore(
        index=index,
        embedding=embeddings,
        namespace=PINECONE_NAMESPACE,
    )
    vectorstore.add_documents(documents=docs, ids=doc_ids)

    sleep(5)
    print(f"¡Ingesta completada! Se indexaron {len(docs)} fragmentos en '{PINECONE_NAMESPACE}'.")


if __name__ == "__main__":
    ingest_pdf()