"""
Test script to verify full RAG pipeline (retrieval + LLM)
"""
from rag import AviationRAG

# Initialize RAG
print("Initializing Aviation RAG...")
rag = AviationRAG()

# Test question
test_question = "What is a flight level?"

print(f"\nTest Question: {test_question}")
print("=" * 60)

print("\nAsking the RAG system...")
try:
    answer = rag.ask(test_question)
    print("\n" + "=" * 60)
    print("ANSWER:")
    print("=" * 60)
    print(answer)
    print("=" * 60)
    print("\n✅ RAG pipeline working successfully!")
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

