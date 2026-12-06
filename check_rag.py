
import chromadb

client = chromadb.PersistentClient(
    path="chroma_db"
)

collection = client.get_collection(
    name="financial_documents"
)

print("\n===== FINSIGHT AI RAG DATABASE =====")

print("Total stored chunks:", collection.count())

results = collection.get(
    limit=5,
    include=["documents", "metadatas"]
)

for i, document in enumerate(results["documents"]):

    print(f"\nChunk {i + 1}:")
    print("Source:", results["metadatas"][i]["source"])
    print("Page:", results["metadatas"][i]["page"])
    print("Content:", document)
