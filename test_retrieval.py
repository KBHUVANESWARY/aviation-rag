"""
Test retrieval accuracy for specific queries
"""
from rag import AviationRAG

# Initialize RAG
print("Initializing Aviation RAG...")
rag = AviationRAG()

# Test different phrasings
test_questions = [
    "What is a flight level?",
    "Flight level definition",
    "Flight levels are referenced to",
    "What pressure datum is used for flight levels?",
]

for question in test_questions:
    print(f"\n{'='*60}")
    print(f"Question: {question}")
    print('='*60)
    
    docs = rag.retriever.invoke(question)
    
    print(f"\nTop 3 chunks:")
    for i, doc in enumerate(docs[:3], 1):
        print(f"\n--- Chunk {i} ---")
        print(f"Content: {doc.page_content[:300]}...")
        print(f"Source: {doc.metadata.get('source', 'Unknown')}")

