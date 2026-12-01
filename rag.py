import os
from pathlib import Path
from dotenv import load_dotenv

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

from pypdf import PdfReader
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2

load_dotenv()

folder = os.path.dirname(os.path.abspath(__file__))
pdf_file = os.path.join(folder, "products_catalog.pdf")
db_folder = os.path.join(folder, "chroma_db")

ONNXMiniLM_L6_V2.DOWNLOAD_PATH = Path(folder) / ".chroma_cache" / "all-MiniLM-L6-v2"

chroma_client = chromadb.PersistentClient(path=db_folder)

embedding_function = DefaultEmbeddingFunction()

collection = chroma_client.get_or_create_collection(
    name="products",
    embedding_function=embedding_function,
)

if collection.count() == 0:
    reader = PdfReader(pdf_file)
    full_text = ""
    for page in reader.pages:
        full_text = full_text + page.extract_text() + "\n"

    parts = full_text.split("Product Name:")
    chunks = []
    for part in parts:
        if part.strip() != "":
            chunks.append("Product Name:" + part.strip())

    chunks[0] = parts[0].strip()

    ids = []
    for i in range(len(chunks)):
        ids.append("chunk_" + str(i))

    collection.add(documents=chunks, ids=ids)
