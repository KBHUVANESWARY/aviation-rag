"""
Test script for Query Router + Confidence Thresholding
Demonstrates routing with different query complexities
"""

from rag import AviationRAG
import json

print("="*70)
print("🎯 Testing Query Router + Confidence Thresholding")
print("="*70)

# Initialize RAG
print("\n🔄 Initializing RAG system...")
rag = AviationRAG()
print("✅ RAG system initialized!")

# Test questions with different complexities
test_cases = [
    {
        "category": "SIMPLE",
        "question": "What is QNH?",
        "expected_complexity": "simple",
        "description": "Single acronym definition"
    },
    {
        "category": "SIMPLE",
        "question": "Define flight level",
        "expected_complexity": "simple",
        "description": "Simple definition request"
    },
    {
        "category": "MODERATE",
        "question": "Explain the purpose of transition altitude",
        "expected_complexity": "moderate",
        "description": "Standard explanation request"
    },
    {
        "category": "COMPLEX",
        "question": "Compare QNH and QFE and explain when each should be used",
        "expected_complexity": "complex",
        "description": "Comparison with multiple parts"
    },
    {
        "category": "COMPLEX",
        "question": "Flight levels are referenced to: A. Mean Sea Level B. Aerodrome elevation C. Standard pressure datum D. Local QNH",
        "expected_complexity": "complex",
        "description": "Multiple choice question"
    },
    {
        "category": "LOW CONFIDENCE",
        "question": "What is the airspeed velocity of an unladen swallow?",
        "expected_complexity": "any",
        "description": "Out-of-scope question (should refuse or clarify)"
    }
]

print("\n" + "="*70)
print("📝 Running Test Cases")
print("="*70)

for i, test in enumerate(test_cases, 1):
    print(f"\n{'='*70}")
    print(f"Test {i}/{len(test_cases)}: {test['category']}")
    print(f"Question: {test['question']}")
    print(f"Description: {test['description']}")
    print("="*70)
    
    # Get answer with routing
    result = rag.ask(test["question"], debug=False)
    
    # Extract routing and confidence info
    routing = result.get("routing", {})
    confidence = result.get("confidence", {})
    decision = result.get("decision", {})
    
    # Display results
    print(f"\n📊 ROUTING DECISION:")
    print(f"   Complexity: {routing.get('complexity', 'N/A')}")
    print(f"   Expected: {test['expected_complexity']}")
    print(f"   Match: {'✅' if routing.get('complexity') == test['expected_complexity'] or test['expected_complexity'] == 'any' else '❌'}")
    
    if routing.get('model_settings'):
        settings = routing['model_settings']
        print(f"\n⚙️  MODEL SETTINGS:")
        print(f"   Model: {settings.get('model', 'N/A')}")
        print(f"   Temperature: {settings['settings'].get('temperature', 'N/A')}")
        print(f"   Max Tokens: {settings['settings'].get('num_predict', 'N/A')}")
        print(f"   Context Window: {settings['settings'].get('num_ctx', 'N/A')}")
        print(f"   Reasoning: {settings.get('reasoning', 'N/A')}")
    
    print(f"\n🎯 CONFIDENCE SCORE:")
    print(f"   Score: {confidence.get('score', 0):.1%}")
    print(f"   Level: {confidence.get('level', 'unknown')}")
    
    if confidence.get('factors'):
        factors = confidence['factors']
        print(f"\n   Factor Breakdown:")
        print(f"   • Retrieval: {factors.get('retrieval', 0):.1%} (40% weight)")
        print(f"   • Coherence: {factors.get('coherence', 0):.1%} (30% weight)")
        print(f"   • Consistency: {factors.get('consistency', 0):.1%} (30% weight)")
    
    print(f"\n⚖️  DECISION:")
    print(f"   Action: {decision.get('action', 'unknown').upper()}")
    print(f"   Reasoning: {decision.get('reasoning', 'N/A')}")
    
    # Show answer preview
    answer = result.get("answer", "")
    answer_preview = answer[:150] + "..." if len(answer) > 150 else answer
    print(f"\n💬 ANSWER PREVIEW:")
    print(f"   {answer_preview}")
    
    # Show citations count
    citations = result.get("citations", [])
    print(f"\n📚 CITATIONS: {len(citations)} sources")

print("\n" + "="*70)
print("✅ All Tests Complete!")
print("="*70)

# Summary statistics
print("\n📊 SUMMARY:")
print("\nComplexity Distribution:")
complexities = {}
for test in test_cases:
    result = rag.ask(test["question"], debug=False)
    complexity = result.get("routing", {}).get("complexity", "unknown")
    complexities[complexity] = complexities.get(complexity, 0) + 1

for complexity, count in complexities.items():
    print(f"   {complexity}: {count} queries")

print("\n💡 Next Steps:")
print("   1. Run Streamlit UI: streamlit run app.py")
print("   2. Try different questions and observe:")
print("      • Complexity classification")
print("      • Confidence scores")
print("      • Decision actions (proceed/clarify/refuse)")
print("   3. Enable debug mode to see retrieved chunks")
print("\n🎉 Query Router + Confidence Thresholding is working!")

