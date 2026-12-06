
import os
import hashlib
import ollama
import chromadb

from pypdf import PdfReader


# Configuration
DOCUMENT_FOLDER = "documents"
CHROMA_FOLDER = "chroma_db"

EMBEDDING_MODEL = "nomic-embed-text"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


# Initialize Ollama
ollama_client = ollama.Client()


# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path=CHROMA_FOLDER
)

collection = chroma_client.get_or_create_collection(
    name="financial_documents",
    metadata={"hnsw:space": "cosine"}
)


# Step 1: Extract text from PDF
def extract_pdf_text(pdf_path):

    reader = PdfReader(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages):

        text = page.extract_text() or ""

        if text.strip():

            extracted_pages.append({
                "page": page_number + 1,
                "text": text
            })

    return extracted_pages


# Step 2: Divide text into chunks
def create_chunks(text):

    chunks = []

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


# Step 3: Generate embeddings
def generate_embeddings(texts):

    response = ollama_client.embed(
        model=EMBEDDING_MODEL,
        input=[
            "search_document: " + text
            for text in texts
        ]
    )

    return response.embeddings


# Step 4: Process and store PDF
def ingest_pdf(pdf_path):

    filename = os.path.basename(pdf_path)

    print(f"\nProcessing: {filename}")

    pages = extract_pdf_text(pdf_path)

    if not pages:
        print("No extractable text found in this PDF.")
        print("It may be a scanned document.")
        return

    all_chunks = []
    all_ids = []
    all_metadata = []

    file_hash = hashlib.sha256(
        os.path.abspath(pdf_path).encode("utf-8")
    ).hexdigest()[:12]

    # Process each page
    for page_data in pages:

        page_number = page_data["page"]

        chunks = create_chunks(page_data["text"])

        for chunk_number, chunk in enumerate(chunks):

            chunk_id = (
                f"{file_hash}_page_{page_number}_"
                f"chunk_{chunk_number}"
            )

            all_chunks.append(chunk)
            all_ids.append(chunk_id)

            all_metadata.append({
                "source": filename,
                "page": page_number,
                "chunk": chunk_number
            })

    if not all_chunks:
        print("No text chunks were generated.")
        return

    print(f"Extracted pages: {len(pages)}")
    print(f"Created chunks: {len(all_chunks)}")

    # Generate embeddings in batches
    batch_size = 16

    for start in range(0, len(all_chunks), batch_size):

        end = start + batch_size

        batch_chunks = all_chunks[start:end]
        batch_ids = all_ids[start:end]
        batch_metadata = all_metadata[start:end]

        embeddings = generate_embeddings(batch_chunks)

        collection.upsert(
            ids=batch_ids,
            documents=batch_chunks,
            embeddings=embeddings,
            metadatas=batch_metadata
        )

    print("PDF successfully stored in ChromaDB!")


# Step 5: Process all PDFs in documents folder
def ingest_documents():

    if not os.path.exists(DOCUMENT_FOLDER):
        os.makedirs(DOCUMENT_FOLDER)

    pdf_files = [
        file for file in os.listdir(DOCUMENT_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print("\nNo PDF files found in documents folder.")
        return

    print("\n===== FINSIGHT AI DOCUMENT INGESTION =====")

    for filename in pdf_files:

        pdf_path = os.path.join(
            DOCUMENT_FOLDER,
            filename
        )

        try:
            ingest_pdf(pdf_path)

        except Exception as e:
            print(f"Error processing {filename}: {e}")

    print("\n===== INGESTION COMPLETED =====")

    print(
        "Total stored chunks:",
        collection.count()
    )


if __name__ == "__main__":

    ingest_documents()
