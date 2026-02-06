import streamlit as st
from rag import AviationRAG
import time

# Page config
st.set_page_config(
    page_title="Aviation AI Assistant",
    page_icon="✈️",
    layout="centered"
)

# Custom CSS for ChatGPT-like interface
st.markdown("""
<style>
    .stApp {
        max-width: 900px;
        margin: 0 auto;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "rag" not in st.session_state:
    with st.spinner("🔄 Initializing AI Assistant..."):
        st.session_state.rag = AviationRAG()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "debug_mode" not in st.session_state:
    st.session_state.debug_mode = False

# Header
st.title("✈️ Aviation AI Assistant")
st.caption("Ask questions about aviation regulations and manuals")

# Display chat history using Streamlit's native chat components
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

        # Display routing and confidence info if available
        if message["role"] == "assistant" and "routing" in message:
            routing = message["routing"]
            confidence = message.get("confidence", {})
            decision = message.get("decision", {})

            # Show confidence badge
            conf_score = confidence.get("score", 0)
            conf_level = confidence.get("level", "unknown")

            if conf_level == "high":
                badge_color = "🟢"
            elif conf_level == "medium":
                badge_color = "🟡"
            else:
                badge_color = "🔴"

            st.caption(f"{badge_color} **Confidence:** {conf_score:.1%} ({conf_level}) | **Complexity:** {routing['complexity']}")

            # Show detailed routing info in expander
            with st.expander("🎯 Routing & Confidence Details", expanded=False):
                st.markdown("**Query Complexity:**")
                st.write(f"- Classification: `{routing['complexity']}`")
                st.write(f"- Reasoning: {routing['model_settings']['reasoning']}")

                st.markdown("**Confidence Breakdown:**")
                factors = confidence.get("factors", {})
                st.write(f"- Retrieval Score: {factors.get('retrieval', 0):.1%}")
                st.write(f"- Answer Coherence: {factors.get('coherence', 0):.1%}")
                st.write(f"- Source Consistency: {factors.get('consistency', 0):.1%}")
                st.write(f"- **Final Score: {conf_score:.1%}**")

                st.markdown("**Decision:**")
                st.write(f"- Action: `{decision.get('action', 'unknown')}`")
                st.write(f"- Reasoning: {decision.get('reasoning', 'N/A')}")

        # Display citations if available
        if message["role"] == "assistant" and "citations" in message and message["citations"]:
            with st.expander("📚 Citations", expanded=False):
                for i, citation in enumerate(message["citations"], 1):
                    if citation.get("page"):
                        st.markdown(f"**[{i}]** {citation['document']} - Page {citation['page']}")
                    else:
                        st.markdown(f"**[{i}]** {citation['document']} - Chunk {citation['chunk_id']}")
                    st.caption(f"_{citation['snippet']}_")

        # Display retrieved chunks if debug mode is enabled
        if message["role"] == "assistant" and "retrieved_chunks" in message and message["retrieved_chunks"]:
            with st.expander("🔍 Retrieved Chunks (Debug)", expanded=False):
                for chunk in message["retrieved_chunks"]:
                    st.markdown(f"**Chunk {chunk['chunk_id']}** - {chunk['document']} (Page {chunk['page']})")
                    st.text_area(
                        f"Content {chunk['chunk_id']}",
                        chunk['content'],
                        height=150,
                        key=f"chunk_{message.get('timestamp', '')}_{chunk['chunk_id']}"
                    )

# Chat input
user_input = st.chat_input("Ask an aviation question...")

if user_input:
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": time.time()
    })

    # Display user message
    with st.chat_message("user"):
        st.write(user_input)

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Searching documents..."):
            start_time = time.time()
            result = st.session_state.rag.ask(user_input, debug=st.session_state.debug_mode)
            elapsed_time = time.time() - start_time

        # Display answer
        st.write(result["answer"])

        # Display routing and confidence info
        if result.get("routing"):
            routing = result["routing"]
            confidence = result.get("confidence", {})
            decision = result.get("decision", {})

            # Show confidence badge
            conf_score = confidence.get("score", 0)
            conf_level = confidence.get("level", "unknown")

            if conf_level == "high":
                badge_color = "🟢"
            elif conf_level == "medium":
                badge_color = "🟡"
            else:
                badge_color = "🔴"

            st.caption(f"⏱️ {elapsed_time:.2f}s | {badge_color} **Confidence:** {conf_score:.1%} ({conf_level}) | **Complexity:** {routing['complexity']}")

            # Show detailed routing info in expander
            with st.expander("🎯 Routing & Confidence Details", expanded=False):
                st.markdown("**Query Complexity:**")
                st.write(f"- Classification: `{routing['complexity']}`")
                st.write(f"- Reasoning: {routing['model_settings']['reasoning']}")

                st.markdown("**Confidence Breakdown:**")
                factors = confidence.get("factors", {})
                st.write(f"- Retrieval Score: {factors.get('retrieval', 0):.1%}")
                st.write(f"- Answer Coherence: {factors.get('coherence', 0):.1%}")
                st.write(f"- Source Consistency: {factors.get('consistency', 0):.1%}")
                st.write(f"- **Final Score: {conf_score:.1%}**")

                st.markdown("**Decision:**")
                st.write(f"- Action: `{decision.get('action', 'unknown')}`")
                st.write(f"- Reasoning: {decision.get('reasoning', 'N/A')}")
        else:
            st.caption(f"⏱️ Response time: {elapsed_time:.2f}s")

        # Display citations
        if result.get("citations"):
            with st.expander("📚 Citations", expanded=False):
                for i, citation in enumerate(result["citations"], 1):
                    if citation.get("page"):
                        st.markdown(f"**[{i}]** {citation['document']} - Page {citation['page']}")
                    else:
                        st.markdown(f"**[{i}]** {citation['document']} - Chunk {citation['chunk_id']}")
                    st.caption(f"_{citation['snippet']}_")

        # Display retrieved chunks if debug mode
        if result.get("retrieved_chunks"):
            with st.expander("🔍 Retrieved Chunks (Debug)", expanded=False):
                for chunk in result["retrieved_chunks"]:
                    st.markdown(f"**Chunk {chunk['chunk_id']}** - {chunk['document']} (Page {chunk['page']})")
                    st.text_area(
                        f"Content {chunk['chunk_id']}",
                        chunk['content'],
                        height=150,
                        key=f"chunk_new_{chunk['chunk_id']}"
                    )

    # Add assistant message to chat
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "citations": result.get("citations", []),
        "retrieved_chunks": result.get("retrieved_chunks", []),
        "routing": result.get("routing"),
        "confidence": result.get("confidence"),
        "decision": result.get("decision"),
        "timestamp": time.time()
    })

    # Rerun to update chat
    st.rerun()

# Sidebar with info
with st.sidebar:
    st.header("ℹ️ About")
    st.write("This AI assistant answers questions based on aviation manuals and regulations.")

    st.header("⚙️ Settings")
    st.session_state.debug_mode = st.checkbox(
        "🔍 Debug Mode",
        value=st.session_state.debug_mode,
        help="Show top 3 retrieved chunks with each answer"
    )

    st.header("📊 Stats")
    st.metric("Messages", len(st.session_state.messages))

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.header("💡 Example Questions")
    st.write("- What is a flight level?")
    st.write("- Define minimum descent altitude")
    st.write("- What is transition altitude?")
