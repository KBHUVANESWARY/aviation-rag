from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
import os
from dotenv import load_dotenv
from query_router import QueryRouter, QueryComplexity

load_dotenv()

# Try to import available LLM providers
try:
    from langchain_ollama import ChatOllama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

try:
    from langchain_openai import ChatOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from huggingface_hub import InferenceClient
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False

class AviationRAG:
    def __init__(self):
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.db = FAISS.load_local(
            "vector_db",
            embeddings,
            allow_dangerous_deserialization=True
        )

        # Optimized retrieval: fewer chunks for faster response
        self.retriever = self.db.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}  # Reduced to 3 for maximum speed
        )

        # Initialize Query Router for complexity-based routing and confidence thresholding
        self.router = QueryRouter()

        # Initialize LLM - Try Ollama first (free), then OpenAI, then Hugging Face
        self.llm = None
        self.llm_type = None

        # Option 1: Try Ollama (FREE - local)
        if OLLAMA_AVAILABLE:
            try:
                print("✅ Using Ollama (local, free) for answer generation")
                self.llm = ChatOllama(
                    model="llama3.2",
                    temperature=0,  # Zero temperature for fastest, most deterministic answers
                    num_predict=150,  # Reduced from 200 for faster responses
                    top_p=0.9,
                    top_k=20,  # Reduced from 40 for speed
                    num_ctx=2048,  # Limit context window
                )
                self.llm_type = "ollama"
                print("   Model: llama3.2 (maximum speed mode)")
            except Exception as e:
                print(f"⚠️  Ollama initialization failed: {e}")
                print("   Make sure Ollama is running and you've pulled llama3.2")
                print("   Run: ollama pull llama3.2")

        # Option 2: Try OpenAI (if Ollama not available)
        if not self.llm and OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            try:
                print("✅ Using OpenAI GPT-3.5-turbo for answer generation")
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.2,
                    max_tokens=300
                )
                self.llm_type = "openai"
            except Exception as e:
                print(f"⚠️  OpenAI initialization failed: {e}")

        # Option 3: Try Hugging Face (if nothing else works)
        if not self.llm and HF_AVAILABLE and os.getenv("HUGGINGFACEHUB_API_TOKEN"):
            print("⚠️  Trying Hugging Face (note: free API has limited model access)")
            self.hf_client = InferenceClient(token=os.getenv("HUGGINGFACEHUB_API_TOKEN"))
            self.models_to_try = [
                "microsoft/Phi-3-mini-4k-instruct",
                "HuggingFaceH4/zephyr-7b-beta",
                "google/flan-t5-large"
            ]
            self.llm_type = "huggingface"

        # If no LLM available
        if not self.llm and self.llm_type != "huggingface":
            print("⚠️  No LLM available - running in RETRIEVAL-ONLY mode")
            print("   FREE Option: Install Ollama from https://ollama.com")
            print("   Then run: ollama pull llama3.2")
            print("   Then run: pip install langchain-ollama")
            self.llm_type = None

        self.prompt = PromptTemplate(
            input_variables=["context", "question"],
            template="""You are an Aviation Regulation Assistant. Answer questions using ONLY the provided context from aviation manuals.

STRICT RULES:
1. Answer ONLY based on the provided context
2. If the answer is not in the context, respond EXACTLY with: "This information is not available in the provided document(s)."
3. Do NOT use external knowledge
4. Be concise and direct

For multiple-choice questions:
- Identify the correct option from the context
- State the answer clearly (e.g., "The correct answer is C.")
- Provide a brief explanation using the context

Context from Aviation Manuals:
{context}

Question: {question}

Answer:"""
        )

    def ask(self, question: str, debug: bool = False) -> dict:
        """
        Ask a question and get answer with citations, routing, and confidence thresholding.

        Returns:
            dict with keys:
                - answer: str
                - citations: list of dicts with {document, page, chunk_id, snippet}
                - retrieved_chunks: list of dicts (only if debug=True)
                - routing: dict with complexity and model settings
                - confidence: dict with score and factors
                - decision: dict with action (proceed/clarify/refuse)
        """
        # Step 1: Classify query complexity
        complexity, complexity_reasoning = self.router.classify_query_complexity(question)

        # Step 2: Route to appropriate model settings
        routing_decision = self.router.route_query(question, complexity)

        # Step 3: Retrieve documents
        docs = self.retriever.invoke(question)

        if not docs:
            return {
                "answer": "This information is not available in the provided document(s).",
                "citations": [],
                "retrieved_chunks": [],
                "routing": {
                    "complexity": complexity.value,
                    "reasoning": complexity_reasoning,
                    "model_settings": routing_decision
                },
                "confidence": {
                    "score": 0.0,
                    "level": "low",
                    "factors": {"retrieval": 0.0, "coherence": 0.0, "consistency": 0.0}
                },
                "decision": {
                    "action": "refuse",
                    "message": "No relevant documents found.",
                    "reasoning": "No documents retrieved"
                }
            }

        # Prepare citations and chunks
        citations = []
        retrieved_chunks = []

        for i, doc in enumerate(docs):
            # Extract metadata
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', 'N/A')

            # Get document name from path
            doc_name = source.split('\\')[-1] if '\\' in source else source.split('/')[-1]

            # Create citation
            citation = {
                "document": doc_name,
                "page": page if page != 'N/A' else None,
                "chunk_id": i + 1,
                "snippet": doc.page_content[:150] + "..." if len(doc.page_content) > 150 else doc.page_content
            }
            citations.append(citation)

            # Store full chunk for debug mode
            if debug:
                retrieved_chunks.append({
                    "chunk_id": i + 1,
                    "document": doc_name,
                    "page": page,
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })

        # Step 4: Apply routed model settings (update LLM configuration)
        if self.llm_type == "ollama":
            # Update Ollama settings based on routing decision
            settings = routing_decision["settings"]
            self.llm.temperature = settings["temperature"]
            self.llm.num_predict = settings["num_predict"]
            self.llm.top_k = settings["top_k"]
            self.llm.num_ctx = settings["num_ctx"]

        # Limit context size based on complexity
        max_context_per_chunk = routing_decision["settings"].get("num_ctx", 2048) // 4
        context = "\n\n".join(d.page_content[:max_context_per_chunk] for d in docs)

        final_prompt = self.prompt.format(
            context=context,
            question=question
        )

        # Step 5: Generate answer using LLM if available
        answer = None
        if self.llm_type == "ollama":
            try:
                response = self.llm.invoke(final_prompt)
                answer = response.content.strip() if hasattr(response, 'content') else str(response).strip()
            except Exception as e:
                print(f"⚠️  Ollama Error: {e}")
                answer = f"⚠️ Ollama Error: {str(e)[:100]}\n\nMake sure Ollama is running!"

        elif self.llm_type == "openai":
            try:
                response = self.llm.invoke(final_prompt)
                answer = response.content.strip() if hasattr(response, 'content') else str(response).strip()
            except Exception as e:
                print(f"⚠️  OpenAI Error: {e}")
                answer = f"⚠️ OpenAI Error: {str(e)[:100]}"

        elif self.llm_type == "huggingface":
            # Try each Hugging Face model until one works
            for model in self.models_to_try:
                try:
                    print(f"🔄 Trying model: {model}")
                    response = self.hf_client.text_generation(
                        prompt=final_prompt,
                        model=model,
                        max_new_tokens=300,
                        temperature=0.2,
                        return_full_text=False
                    )
                    print(f"✅ Success with model: {model}")
                    answer = response.strip()
                    break
                except Exception as e:
                    print(f"⚠️  Model {model} failed: {str(e)[:100]}")
                    continue

            if not answer:
                # All HF models failed
                print("❌ All Hugging Face models failed.")
                answer = "⚠️ All LLM models unavailable via free Hugging Face API.\n\n💡 Install OpenAI: pip install langchain-openai"

        else:
            # Retrieval-only mode
            answer = "📄 RETRIEVAL-ONLY MODE (No LLM configured)\n\n💡 To enable FREE AI answers:\n1. Download Ollama: https://ollama.com\n2. Run: ollama pull llama3.2\n3. Run: pip install langchain-ollama\n4. Restart this app"

        # Step 6: Calculate confidence based on retrieval, answer, and sources
        confidence = self.router.calculate_confidence(question, docs, answer)

        # Step 7: Decide whether to proceed, clarify, or refuse
        decision = self.router.should_refuse_or_clarify(confidence, question)

        # Step 8: Build final response based on decision
        routing_info = {
            "complexity": complexity.value,
            "reasoning": complexity_reasoning,
            "model_settings": routing_decision
        }

        if decision["action"] == "refuse":
            # Low confidence - refuse to answer
            return {
                "answer": decision["message"],
                "citations": citations,
                "retrieved_chunks": retrieved_chunks if debug else [],
                "routing": routing_info,
                "confidence": confidence,
                "decision": decision
            }

        elif decision["action"] == "clarify":
            # Medium confidence - ask for clarification
            return {
                "answer": decision["message"],
                "citations": citations,
                "retrieved_chunks": retrieved_chunks if debug else [],
                "routing": routing_info,
                "confidence": confidence,
                "decision": decision
            }

        else:  # proceed
            # High confidence - return answer
            return {
                "answer": answer,
                "citations": citations,
                "retrieved_chunks": retrieved_chunks if debug else [],
                "routing": routing_info,
                "confidence": confidence,
                "decision": decision
            }
