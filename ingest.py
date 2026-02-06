import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

PDF_DIR = r"data\Zoho WorkDrive"
VECTOR_DB = "vector_db"

def ingest():
    documents = []

    # Walk through all subdirectories to find PDFs
    for root, dirs, files in os.walk(PDF_DIR):
        for file in files:
            if file.endswith(".pdf"):
                file_path = os.path.join(root, file)
                print(f"Loading: {file}")
                try:
                    loader = PyPDFLoader(file_path)
                    docs = loader.load()
                    documents.extend(docs)
                    print(f"  ✅ Loaded {len(docs)} pages")
                except Exception as e:
                    print(f"  ⚠️ Error: {str(e)[:100]}")

    print(f"Loaded {len(documents)} pages")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )
    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(VECTOR_DB)

    print("✅ FAISS index created successfully")

if __name__ == "__main__":
    ingest()

