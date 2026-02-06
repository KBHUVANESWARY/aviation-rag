# ✈️ Aviation RAG System (Level‑1 → Level‑2)

A **production‑oriented Retrieval‑Augmented Generation (RAG) project** for the aviation domain.
This repository demonstrates how a **basic RAG system (Level‑1)** can be systematically upgraded to a **safer, cost‑efficient, and more reliable system (Level‑2)** using **Query Routing** and **Confidence Thresholding**.

---

## 📌 Project Motivation

Large Language Models can hallucinate when:

* the question is ambiguous
* the knowledge is missing
* the model is forced to answer everything

This project solves those issues by:

* grounding answers in aviation documents
* dynamically selecting the right model
* refusing or asking clarification when confidence is low

---

## 🧠 System Levels

### 🔹 Level‑1: Baseline RAG

* Vector‑based retrieval (FAISS)
* Single strong LLM
* Always answers
* No confidence awareness

### 🔹 Level‑2: Enhanced RAG

* Query complexity & ambiguity analysis
* Model routing (small vs strong LLM)
* Confidence scoring
* Clarification or refusal when needed

---

## 🏗️ Architecture Overview

```
Documents
 → Chunking
 → Embeddings
 → FAISS Vector Store

User Query
 → Retrieval
 → LLM
 → Answer
```

### Level‑2 Extension

```
User Query
 → Query Analysis
 → Model Router
 → Retrieval (same as Level‑1)
 → Answer Generation
 → Confidence Gate
 → Answer / Clarify / Refuse
```

---

## 🧰 Tech Stack

| Component   | Tool                 |
| ----------- | -------------------- |
| Language    | Python               |
| Framework   | LangChain            |
| Vector DB   | FAISS                |
| Embeddings  | HuggingFace (MiniLM) |
| LLM Runtime | Ollama               |
| Models      | phi‑3, llama‑3       |
| Domain      | Aviation             |

---

## 📂 Project Structure

```
aviation‑rag/
│
├── aviation_docs.txt          # Knowledge base
├── level1_rag.py              # Level‑1 baseline RAG
├── level2_router_rag.py       # Level‑2 routing & confidence logic
├── build_index.py             # Vector store creation
├── requirements.txt
└── README.md
```

---

## 📄 Data Ingestion

* Aviation documents are stored in `aviation_docs.txt`
* Documents are split into overlapping chunks
* Each chunk is embedded using a sentence‑transformer
* Embeddings are stored in FAISS for fast similarity search

---

## 🔹 Level‑1: Baseline RAG

### Flow

```
Query → Vector Retrieval → LLM → Answer
```

### Characteristics

* Simple and effective
* Works well for direct factual queries
* Cannot handle ambiguity safely

### Example

```
User: What is QNH?
System: (Correct answer)

User: Explain pressure setting
System: (Answers without clarification)
```

---

## 🔹 Level‑2: Query Router + Confidence Thresholding

### Why Level‑2?

* Reduce hallucinations
* Optimize LLM usage cost
* Improve reliability in safety‑critical domains

---

## 🔀 Query Routing

Queries are analyzed based on:

* length
* reasoning keywords
* ambiguity

| Query Type        | Routed Model         |
| ----------------- | -------------------- |
| Simple factual    | Small LLM (phi‑3)    |
| Complex reasoning | Strong LLM (llama‑3) |

---

## 📊 Confidence Calculation

Final confidence is computed using:

```
0.4 × Retrieval Relevance
+ 0.3 × LLM Self‑Confidence
+ 0.3 × Answer Coverage
```

---

## 🚦 Decision Thresholds

| Confidence Score | Action            |
| ---------------- | ----------------- |
| ≥ 0.75           | Answer normally   |
| 0.45 – 0.74      | Ask clarification |
| < 0.45           | Refuse to answer  |

---

## 💬 Clarification Example

```
User: Explain pressure setting
System: Do you mean QNH, QFE, or QFF?
```

---

## ⛔ Refusal Example

```
User: What will ICAO rules be in 2035?
System: I don’t have enough reliable information to answer this accurately.
```

---

## 📈 Level‑1 vs Level‑2 Comparison

| Feature               | Level‑1 | Level‑2 |
| --------------------- | ------- | ------- |
| Vector Retrieval      | ✅       | ✅       |
| Model Routing         | ❌       | ✅       |
| Confidence Awareness  | ❌       | ✅       |
| Clarification         | ❌       | ✅       |
| Refusal               | ❌       | ✅       |
| Hallucination Control | Low     | High    |

---

## ▶️ How to Run

### 1️⃣ Install Dependencies

```
pip install -r requirements.txt
```

### 2️⃣ Start Ollama

```
ollama serve
```

### 3️⃣ Pull Models

```
ollama pull llama3
ollama pull phi3
```

### 4️⃣ Build Vector Store

```
python build_index.py
```

### 5️⃣ Run Queries

```python
from level2_router_rag import ask_level2
from level1_rag import load_retriever

retriever = load_retriever()
print(ask_level2("Explain QNH", retriever))
```

---

## 🎯 Use Cases

* Aviation training assistants
* Pilot knowledge systems
* Safety‑critical Q&A
* Enterprise document chatbots

---

## 🚀 Future Improvements

* Hybrid retrieval (BM25 + Vector)
* Cross‑encoder reranking
* UI with Streamlit / FastAPI
* Logging & evaluation metrics

---

## 🖥️ User Interface (UI)

This project provides **two UI options** so the system can be demonstrated in different environments:

---

### 🔹 Option 1: Streamlit UI (Fast Demo & Academic Use)

Streamlit is used for **quick prototyping and demo videos**.

**Features:**

* Simple chat-style interface
* Instant query testing
* Ideal for demos, reviews, and viva

**How it works:**

```
User Input (Streamlit)
 → ask_level2()
 → Query Router
 → RAG Pipeline
 → Response shown on UI
```

**Run Streamlit UI:**

```bash
streamlit run streamlit_app.py
```

---

### 🔹 Option 2: Flask UI (Production‑Style Backend)

Flask is used to simulate a **real-world backend API**.

**Features:**

* REST API (`/ask` endpoint)
* Easy integration with frontend apps
* Suitable for deployment

**How it works:**

```
Frontend / Postman
 → Flask API (/ask)
 → ask_level2()
 → JSON Response
```

**Run Flask App:**

```bash
python app.py
```

---

## 📂 Updated Project Structure

```
aviation‑rag/
│
├── aviation_docs.txt
├── build_index.py
├── level1_rag.py
├── level2_router_rag.py
│
├── app.py                 # Flask backend
├── streamlit_app.py       # Streamlit UI
│
├── requirements.txt
└── README.md
```

---

## 🌐 Flask API Example

**Endpoint:**

```
POST /ask
```

**Request JSON:**

```json
{
  "query": "Explain QNH"
}
```

**Response JSON:**

```json
{
  "answer": "QNH is the pressure setting..."
}

* Use **Streamlit** for live demo
* Explain architecture + routing
* Show clarification and refusal cases

---

## 🏁 Conclusion

This project demonstrates a **complete, end‑to‑end RAG system** with:

* Knowledge grounding
* Intelligent query routing
* Confidence‑aware answering
* Multiple UI options (Streamlit + Flask)

It reflects a **production‑ready mindset**, not just model usage.

