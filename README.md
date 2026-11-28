# ComercialGuard AI

**Asistente Comercial RAG, Generador de Contenido y Auditoría Ética de IA**

Prototipo web desarrollado en local con Python y Flask para el proyecto final (AI Hackathon — Módulo 6). **ComercialGuard AI** permite a equipos comerciales y de marketing consultar un catálogo oficial de productos y políticas en PDF, generar material listo para clientes o redes sociales y auditar en tiempo real que las respuestas estén 100% fundamentadas en el documento, evitando alucinaciones en precios, ingredientes o descuentos.

---

## Integración de conocimientos del programa

| Área / Módulo | Implementación en el proyecto | Tecnologías |
| :--- | :--- | :--- |
| **Prompt Engineering y Generación** | Cuatro modos especializados: Consulta de Catálogo, Post para Redes Sociales, Correo Comercial B2B y Resumen Ejecutivo. | Azure OpenAI (`gpt-4.1-mini`), LangChain (`ChatPromptTemplate`) |
| **Bases de Datos Vectoriales** | Ingesta automatizada de PDF con fragmentación controlada (`chunk_size=1000`, `overlap=100`) e IDs determinísticos (SHA-256) para evitar duplicados. | Pinecone, `text-embedding-3-large` (3072 dimensiones) |
| **Arquitectura RAG** | Recuperación semántica de los fragmentos más relevantes del catálogo con citación obligatoria de páginas y visor de contexto transparente. | LangChain, `PyPDFLoader`, `PineconeVectorStore` |
| **Evaluación y Ética de IA** | Botón de auditoría en tiempo real que califica cada respuesta (escala 1 a 5) en **Fundamentación (Groundedness)**, **Relevancia** y **Coherencia**. | Azure AI Evaluation SDK |
| **Integración y Producto Web** | Interfaz web local con pruebas rápidas preconfiguradas, visor de contexto RAG y protección de credenciales mediante variables de entorno. | Flask, HTML/CSS/JavaScript, `python-dotenv` |

---

## Estructura del proyecto

```text
asistente-comercial-rag/
├── docs/
│   └── catalogo_comercial.pdf   # Catálogo ficticio de 3 páginas (Alimentos del Oriente S.A. / NutriCrisp)
├── templates/
│   └── index.html               # Interfaz web (selector de modos, pruebas rápidas, visor RAG y auditoría)
├── app.py                       # Servidor Flask con rutas /api/chat y /api/evaluate
├── ingest.py                    # Script de lectura del PDF e indexación vectorial en Pinecone
├── crear_catalogo.py            # Script auxiliar con fpdf2 para generar el catálogo PDF de prueba
├── requirements.txt             # Dependencias de Python
├── .gitignore                   # Excluye .env, entornos virtuales y archivos locales
└── README.md                    # Documentación del proyecto
```

---

## Requisitos previos

* Python 3.10 o superior (probado en Python 3.13 en Windows).
* Credenciales activas de **Azure OpenAI** (`gpt-4.1-mini` y `text-embedding-3-large`).
* Cuenta y clave de API de **Pinecone**.

---

## Instalación y ejecución local

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/jbarberyzambrana-afk/comercialguard-ai.git](https://github.com/jbarberyzambrana-afk/comercialguard-ai.git)
   cd comercialguard-ai
   ```

2. **Instalar dependencias:**
   ```powershell
   py -m pip install -r requirements.txt
   ```

3. **Configurar variables de entorno:**
   Crea un archivo `.env` en la raíz del proyecto con la siguiente estructura y completa tus claves privadas:
   ```env
   AZURE_OPENAI_API_KEY=tu_clave_de_azure_openai
   AZURE_OPENAI_API_BASE=[https://tu-recurso.openai.azure.com/openai/v1](https://tu-recurso.openai.azure.com/openai/v1)
   AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-large
   AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4.1-mini
   EMBEDDING_DIMENSIONS=3072
   PINECONE_API_KEY=tu_clave_de_pinecone
   PINECONE_INDEX_NAME=khipus-unit3-3072
   PINECONE_NAMESPACE=catalogo-comercial
   ```

4. **Generar el catálogo PDF de prueba (opcional si ya existe en `docs/`):**
   ```powershell
   py crear_catalogo.py
   ```

5. **Ejecutar la ingesta vectorial en Pinecone:**
   ```powershell
   py ingest.py
   ```

6. **Iniciar la aplicación web local:**
   ```powershell
   py app.py
   ```
   Abre tu navegador en `http://127.0.0.1:5000`.

---

## Ética e IA Responsable

* **Prevención de alucinaciones:** Los prompts del sistema restringen las respuestas exclusivamente al contenido recuperado del PDF. Si un producto, precio o descuento no existe en el catálogo, el asistente lo declara explícitamente.
* **Transparencia:** El botón **Ver contexto RAG** permite inspeccionar los fragmentos exactos recuperados de Pinecone antes de usar o enviar el contenido generado.
* **Auditoría verificable:** El botón **Auditar Respuesta** ejecuta en vivo los evaluadores de `azure-ai-evaluation` para validar la fundamentación fáctica, relevancia y coherencia antes de compartir información con clientes.
* **Privacidad y seguridad:** El catálogo utilizado es 100% ficticio y las credenciales se gestionan exclusivamente mediante `.env` (ignorado por Git).

---

## Autor

**José Alberto Barbery Zambrana**  
Proyecto individual — Módulo 6: AI Hackathon