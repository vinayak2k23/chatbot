"""app.py – Streamlit UI for the LangChain + Groq chatbot.

Run with:
    streamlit run app.py
"""

import os
import uuid
import warnings

# Suppress noisy HuggingFace / torchvision warnings before any imports
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Vinayak AI – Powered by Groq",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ── Internal imports ──────────────────────────────────────────────────────────
from chatbot.llm import get_llm, AVAILABLE_MODELS, DEFAULT_MODEL
from chatbot.memory import get_session_history, clear_session
from chatbot.prompt import build_prompt
from chatbot.rag import load_document, retrieve_context, has_document, clear_rag
from chatbot.guardrails import check_input, check_output
from chatbot.middleware import build_default_pipeline

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── Force dark theme everywhere ── */
    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #0a0a1a !important;
        color: #e8e8f0 !important;
    }
    .stApp {
        background: linear-gradient(160deg, #0a0a1a 0%, #111133 50%, #0c0c22 100%) !important;
    }

    /* ── Chat input – fix invisible text ── */
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] input,
    .stChatInput textarea,
    .stChatInput input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="input"] input {
        color: #1a1a2e !important;
        background-color: #f0f0ff !important;
        caret-color: #6c63ff !important;
        font-size: 15px !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #6b6b8a !important;
    }
    [data-testid="stChatInput"] {
        background: #f0f0ff !important;
        border: 1.5px solid rgba(108,99,255,0.5) !important;
        border-radius: 22px !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: rgba(10,10,26,0.95) !important;
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    section[data-testid="stSidebar"] *,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #c9c9e0 !important;
    }

    /* ── Chat messages ── */
    .stChatMessage {
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 14px !important;
    }
    .stChatMessage p, .stChatMessage div, .stChatMessage span {
        color: #e8e8f0 !important;
    }
    [data-testid="stChatMessage-user"] {
        background: linear-gradient(135deg, rgba(108,99,255,0.3), rgba(79,70,229,0.3)) !important;
        border-color: rgba(108,99,255,0.4) !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #6c63ff, #4f46e5) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(108,99,255,0.4) !important;
    }
    h1, h2, h3 { color: #e8e8f0 !important; }
    .main-title {
        text-align: center;
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6c63ff, #8b83ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        text-align: center;
        color: #9191b0;
        font-size: 0.9rem;
        margin-bottom: 1.5rem;
    }
    .stAlert { border-radius: 10px !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Session state initialisation ──────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]

if "messages" not in st.session_state:
    st.session_state.messages = []   # {"role": ..., "content": ...}

if "rag_active" not in st.session_state:
    st.session_state.rag_active = False

if "doc_loaded" not in st.session_state:
    st.session_state.doc_loaded = False

if "doc_name" not in st.session_state:
    st.session_state.doc_name = None

if "pipeline" not in st.session_state:
    st.session_state.pipeline = build_default_pipeline()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🤖 Vinayak AI")
    st.caption("Powered by LangChain + Groq")
    st.divider()

    # Model selector
    selected_model = st.selectbox(
        "🧠 Model",
        options=AVAILABLE_MODELS,
        index=AVAILABLE_MODELS.index(DEFAULT_MODEL),
        help="Choose the Groq model for responses.",
    )

    temperature = 0.7  # fixed internally

    st.divider()

    # Session management
    st.markdown("**💬 Session**")
    st.code(f"ID: {st.session_state.session_id}", language=None)
    if st.button("🔄 New Session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())[:8]
        st.session_state.messages = []
        st.rerun()
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        clear_session(st.session_state.session_id)
        st.session_state.messages = []
        st.rerun()

    st.divider()

    # RAG controls
    st.markdown("**📄 Document Q&A (RAG)**")
    uploaded_file = st.file_uploader(
        "Upload a PDF or TXT file",
        type=["pdf", "txt"],
        help="The bot will use this document to ground its answers.",
    )

    if uploaded_file is not None:
        if uploaded_file.name != st.session_state.doc_name:
            with st.spinner("Indexing document…"):
                try:
                    n_chunks = load_document(uploaded_file.read(), uploaded_file.name)
                    st.session_state.doc_loaded = True
                    st.session_state.doc_name = uploaded_file.name
                    st.session_state.rag_active = True
                    st.success(f"Indexed {n_chunks} chunks from **{uploaded_file.name}**")
                except Exception as exc:
                    st.error(f"Failed to load document: {exc}")

    if st.session_state.doc_loaded:
        st.session_state.rag_active = st.toggle(
            "Use uploaded document",
            value=st.session_state.rag_active,
        )
        if st.button("🗂️ Clear Document", use_container_width=True):
            clear_rag()
            st.session_state.doc_loaded = False
            st.session_state.doc_name = None
            st.session_state.rag_active = False
            st.rerun()
    else:
        st.caption("No document loaded yet.")

    st.divider()
    st.caption("🔒 Guardrails active · Logs to console")


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<h1 class="main-title">🤖 Vinayak AI</h1>', unsafe_allow_html=True)

if st.session_state.rag_active and st.session_state.doc_loaded:
    st.info(f"📎 RAG active — using **{st.session_state.doc_name}**")

# ── Render existing conversation ──────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "👤"):
        st.markdown(msg["content"])


# ── Core chat function (replaces deprecated RunnableWithMessageHistory) ───────
def invoke_chain(user_input: str, rag_context: str, temperature: float, model: str) -> str:
    """Build prompt, invoke LLM with message history, return response text."""
    session_history = get_session_history(st.session_state.session_id)
    with_rag = bool(rag_context)

    prompt = build_prompt(with_rag=with_rag)
    llm = get_llm(temperature=temperature, model=model)
    chain = prompt | llm

    # Sliding window: keep last 10 messages (~5 turns) to avoid 413 too-large errors
    MAX_HISTORY = 10
    all_msgs = session_history.messages
    trimmed_history = all_msgs[-MAX_HISTORY:] if len(all_msgs) > MAX_HISTORY else all_msgs

    invoke_input = {
        "input": user_input,
        "history": trimmed_history,
    }
    if with_rag:
        invoke_input["rag_context"] = rag_context

    result = chain.invoke(invoke_input)
    response_text = result.content

    # Persist full turn to history (storage is unbounded; only LLM window is capped)
    from langchain_core.messages import HumanMessage, AIMessage
    session_history.add_message(HumanMessage(content=user_input))
    session_history.add_message(AIMessage(content=response_text))

    return response_text


# ── Chat input handler ────────────────────────────────────────────────────────
if user_input := st.chat_input("Ask me anything…"):

    # 1. Input guardrail
    is_safe, reason = check_input(user_input)
    if not is_safe:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(reason)
        st.session_state.messages.append({"role": "assistant", "content": reason})
        st.stop()

    # 2. Show user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 3. Retrieve RAG context if active
    rag_context = ""
    if st.session_state.rag_active and has_document():
        with st.spinner("🔍 Retrieving relevant context…"):
            rag_context = retrieve_context(user_input, k=4)

    # 4. Define chain_fn for middleware
    def chain_fn(ctx: dict) -> str:
        return invoke_chain(
            user_input=ctx["input"],
            rag_context=ctx.get("rag_context", ""),
            temperature=ctx["temperature"],
            model=ctx["model"],
        )

    ctx = {
        "input": user_input,
        "session_id": st.session_state.session_id,
        "temperature": temperature,
        "rag_context": rag_context,
        "model": selected_model,
    }

    try:
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Thinking…"):
                raw_output = st.session_state.pipeline.run(ctx, chain_fn)

            # 5. Output guardrail
            out_safe, out_reason = check_output(raw_output)
            final_reply = raw_output if out_safe else out_reason

            st.markdown(final_reply)

        st.session_state.messages.append({"role": "assistant", "content": final_reply})

    except EnvironmentError as e:
        st.error(f"Configuration error: {e}")
    except Exception as e:
        err_msg = f"Something went wrong: {e}"
        with st.chat_message("assistant", avatar="🤖"):
            st.error(err_msg)
        st.session_state.messages.append({"role": "assistant", "content": err_msg})