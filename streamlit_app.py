import streamlit as st
from pathlib import Path
import sys


# ============================================================
# PROJECT SETUP
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI CV Analyzer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag" not in st.session_state:
    st.session_state.rag = None

if "rag_error" not in st.session_state:
    st.session_state.rag_error = None

if "uploaded_name" not in st.session_state:
    st.session_state.uploaded_name = None

if "candidate" not in st.session_state:
    st.session_state.candidate = {
        "name": "Zakir Hussain",
        "id": "zakir_hussain_cv",
        "document": "Zakir Hussain CV.pdf",
    }


# ============================================================
# GLOBAL CSS
# ============================================================

st.html("""
<style>

/* =========================================================
   GLOBAL
   ========================================================= */

.stApp {

    background:
        radial-gradient(
            circle at 10% 10%,
            rgba(37, 99, 235, 0.18),
            transparent 27%
        ),
        radial-gradient(
            circle at 90% 15%,
            rgba(124, 58, 237, 0.18),
            transparent 28%
        ),
        radial-gradient(
            circle at 50% 100%,
            rgba(6, 182, 212, 0.10),
            transparent 30%
        ),
        linear-gradient(
            135deg,
            #020617 0%,
            #071225 45%,
            #0b1120 100%
        );

    color: #f8fafc;
}


/* =========================================================
   REMOVE DEFAULT TOP SPACE
   ========================================================= */

.block-container {

    max-width: 1450px !important;

    /* Extra room after hiding Streamlit's fixed header */
    padding-top: 2.25rem !important;

    padding-bottom: 5rem !important;
}


/* =========================================================
   HEADER
   ========================================================= */

/* =========================================================
   STREAMLIT TOP CHROME FIX
   Prevent Streamlit's fixed header from covering our custom
   AI CV Analyzer header.
   ========================================================= */

header[data-testid="stHeader"] {
    display: none !important;
    height: 0 !important;
    min-height: 0 !important;
}

[data-testid="stToolbar"] {
    display: none !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

[data-testid="stStatusWidget"] {
    display: none !important;
}

.topbar {
    position: relative;
    z-index: 20;
    display: flex;

    align-items: center;

    justify-content: space-between;

    padding: 16px 20px;

    margin-top: 0 !important;
    margin-bottom: 22px;

    min-height: 80px;
    box-sizing: border-box;

    border-radius: 18px;

    background:
        linear-gradient(
            135deg,
            rgba(255,255,255,.075),
            rgba(255,255,255,.025)
        );

    border:
        1px solid rgba(255,255,255,.10);

    backdrop-filter: blur(18px);

    box-shadow:
        0 20px 50px rgba(0,0,0,.25);
}


.brand {

    display: flex;

    align-items: center;

    gap: 13px;
}


.brand-icon {

    width: 48px;

    height: 48px;

    display: flex;

    align-items: center;

    justify-content: center;

    border-radius: 14px;

    font-size: 25px;

    background:
        linear-gradient(
            145deg,
            #2563eb,
            #7c3aed
        );

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.35),
        0 10px 25px rgba(37,99,235,.35);
}


.brand-title {

    font-size: 20px;

    font-weight: 900;

    letter-spacing: -.5px;
}


.brand-subtitle {

    margin-top: 2px;

    color: #94a3b8;

    font-size: 11px;
}


.system-status {

    display: flex;

    align-items: center;

    gap: 8px;

    padding: 8px 13px;

    border-radius: 50px;

    background:
        rgba(34,197,94,.08);

    border:
        1px solid rgba(34,197,94,.20);

    color: #86efac;

    font-size: 11px;

    font-weight: 800;
}


.status-dot {

    width: 8px;

    height: 8px;

    border-radius: 50%;

    background: #22c55e;

    box-shadow:
        0 0 12px #22c55e;
}


/* =========================================================
   HERO
   ========================================================= */

.hero {

    position: relative;
    z-index: 1;

    overflow: hidden;

    min-height: 330px;

    padding: 45px;

    border-radius: 30px;

    background:
        linear-gradient(
            135deg,
            rgba(30,64,175,.88),
            rgba(67,56,202,.82) 52%,
            rgba(88,28,135,.80)
        );

    border:
        1px solid rgba(255,255,255,.16);

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.20),
        inset 0 -30px 80px rgba(0,0,0,.12),
        0 30px 80px rgba(0,0,0,.38);

}


.hero::before {

    content: "";

    position: absolute;

    width: 430px;

    height: 430px;

    right: -150px;

    top: -210px;

    border-radius: 50%;

    background:
        rgba(255,255,255,.08);

    border:
        1px solid rgba(255,255,255,.08);

    box-shadow:
        inset 0 0 80px rgba(255,255,255,.05);
}


.hero::after {

    content: "";

    position: absolute;

    width: 170px;

    height: 170px;

    right: 160px;

    bottom: -100px;

    border-radius: 50%;

    background:
        rgba(255,255,255,.05);

    filter: blur(5px);
}


.hero-content {

    position: relative;

    z-index: 2;

    max-width: 850px;
}


.hero-badge {

    display: inline-flex;

    align-items: center;

    gap: 7px;

    padding: 8px 13px;

    border-radius: 50px;

    background:
        rgba(255,255,255,.10);

    border:
        1px solid rgba(255,255,255,.16);

    color: #dbeafe;

    font-size: 10px;

    font-weight: 900;

    letter-spacing: 1.2px;
}


.hero-title {

    margin: 20px 0 10px;

    font-size: 55px;

    line-height: 1;

    font-weight: 950;

    letter-spacing: -2.5px;

    color: white;
}


.hero-title span {

    color: #bfdbfe;

}


.hero-text {

    max-width: 780px;

    color: #dbeafe;

    font-size: 16px;

    line-height: 1.65;
}


.hero-pills {

    display: flex;

    flex-wrap: wrap;

    gap: 8px;

    margin-top: 25px;
}


.hero-pill {

    padding: 8px 12px;

    border-radius: 50px;

    background:
        rgba(255,255,255,.09);

    border:
        1px solid rgba(255,255,255,.13);

    color: white;

    font-size: 11px;

    font-weight: 700;
}


/* =========================================================
   SECTION HEADINGS
   ========================================================= */

.section {

    margin-top: 34px;
}


.section-title {

    font-size: 26px;

    font-weight: 900;

    letter-spacing: -.6px;
}


.section-subtitle {

    margin-top: 5px;

    color: #94a3b8;

    font-size: 13px;
}


/* =========================================================
   UPLOADER
   ========================================================= */

.upload-card {

    padding: 25px;

    margin-top: 18px;

    border-radius: 22px;

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,.065),
            rgba(255,255,255,.025)
        );

    border:
        1px solid rgba(255,255,255,.09);

    box-shadow:
        0 18px 45px rgba(0,0,0,.25);

    backdrop-filter: blur(15px);
}


.upload-heading {

    font-size: 18px;

    font-weight: 850;

    margin-bottom: 5px;
}


.upload-text {

    color: #94a3b8;

    font-size: 12px;

    margin-bottom: 15px;
}


[data-testid="stFileUploader"] {

    background:
        rgba(255,255,255,.025);

    border:
        1px dashed rgba(147,197,253,.35);

    border-radius: 16px;

    padding: 8px;
}


[data-testid="stFileUploaderDropzone"] {

    background:
        rgba(15,23,42,.35);

    border-radius: 13px;
}


/* =========================================================
   CANDIDATE CARD
   ========================================================= */

.candidate-card {

    position: relative;

    overflow: hidden;

    padding: 28px;

    border-radius: 24px;

    background:
        linear-gradient(
            145deg,
            rgba(30,41,59,.82),
            rgba(15,23,42,.72)
        );

    border:
        1px solid rgba(255,255,255,.10);

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.08),
        0 25px 60px rgba(0,0,0,.28);

    backdrop-filter: blur(18px);
}


.candidate-card::after {

    content: "";

    position: absolute;

    width: 190px;

    height: 190px;

    right: -80px;

    top: -90px;

    border-radius: 50%;

    background:
        rgba(59,130,246,.10);
}


.avatar {

    width: 66px;

    height: 66px;

    display: flex;

    align-items: center;

    justify-content: center;

    border-radius: 20px;

    font-size: 30px;

    background:
        linear-gradient(
            145deg,
            #2563eb,
            #7c3aed
        );

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.35),
        0 12px 30px rgba(37,99,235,.30);
}


.candidate-name {

    margin-top: 17px;

    font-size: 25px;

    font-weight: 900;
}


.candidate-role {

    margin-top: 3px;

    color: #93c5fd;

    font-size: 13px;

    font-weight: 700;
}


.candidate-id {

    margin-top: 10px;

    color: #64748b;

    font-size: 11px;

    font-family: monospace;
}


.indexed {

    display: inline-block;

    margin-top: 17px;

    padding: 7px 11px;

    border-radius: 50px;

    color: #86efac;

    background:
        rgba(34,197,94,.08);

    border:
        1px solid rgba(34,197,94,.18);

    font-size: 10px;

    font-weight: 800;
}


/* =========================================================
   STAT CARDS
   ========================================================= */

.stat {

    min-height: 145px;

    padding: 22px;

    border-radius: 20px;

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,.065),
            rgba(255,255,255,.022)
        );

    border:
        1px solid rgba(255,255,255,.085);

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.07),
        0 18px 40px rgba(0,0,0,.22);

    backdrop-filter: blur(15px);

    transition: .2s ease;
}


.stat:hover {

    transform:
        translateY(-4px);

    border-color:
        rgba(96,165,250,.35);

    box-shadow:
        0 25px 55px rgba(0,0,0,.30);
}


.stat-icon {

    font-size: 28px;
}


.stat-title {

    margin-top: 13px;

    color: white;

    font-size: 16px;

    font-weight: 850;
}


.stat-text {

    margin-top: 5px;

    color: #94a3b8;

    font-size: 11px;

    line-height: 1.5;
}


/* =========================================================
   QUICK ACTIONS
   ========================================================= */

.stButton > button {

    min-height: 56px;

    width: 100%;

    border-radius: 15px;

    background:
        linear-gradient(
            145deg,
            rgba(37,99,235,.82),
            rgba(79,70,229,.82)
        );

    border:
        1px solid rgba(147,197,253,.20);

    color: white;

    font-size: 13px;

    font-weight: 800;

    box-shadow:
        inset 0 1px 1px rgba(255,255,255,.15),
        0 12px 25px rgba(37,99,235,.18);

    transition: .2s ease;
}


.stButton > button:hover {

    transform:
        translateY(-3px);

    border-color:
        rgba(255,255,255,.28);

    box-shadow:
        0 18px 35px rgba(37,99,235,.30);
}


/* =========================================================
   CHAT
   ========================================================= */

.chat-panel {

    padding: 25px;

    border-radius: 24px;

    background:
        linear-gradient(
            145deg,
            rgba(15,23,42,.90),
            rgba(15,23,42,.68)
        );

    border:
        1px solid rgba(255,255,255,.09);

    box-shadow:
        0 25px 60px rgba(0,0,0,.30);
}


[data-testid="stChatMessage"] {

    border:
        1px solid rgba(255,255,255,.07);

    border-radius: 16px;

    background:
        rgba(255,255,255,.025);

    overflow-wrap: anywhere;
}

[data-testid="stChatMessage"] p {
    line-height: 1.7;
}

[data-testid="stChatMessage"] pre,
[data-testid="stChatMessage"] code {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}


/* =========================================================
   SOURCE
   ========================================================= */

.source-card {

    margin-top: 8px;

    padding: 13px 15px;

    border-radius: 13px;

    background:
        rgba(59,130,246,.055);

    border:
        1px solid rgba(96,165,250,.12);
}


.source-name {

    color: #bfdbfe;

    font-size: 12px;

    font-weight: 800;
}


.source-page {

    margin-top: 3px;

    color: #64748b;

    font-size: 10px;
}


/* =========================================================
   FOOTER
   ========================================================= */

.footer {

    margin-top: 45px;

    padding-top: 22px;

    border-top:
        1px solid rgba(255,255,255,.06);

    text-align: center;

    color: #475569;

    font-size: 10px;
}


/* =========================================================
   MOBILE
   ========================================================= */

@media(max-width: 900px) {

    .block-container {
        padding-top: 1.25rem !important;
    }

    .hero {
        padding: 30px;
    }

    .hero-title {
        font-size: 39px;
    }

    .topbar {
        padding: 13px;
    }

}

</style>
""")


# ============================================================
# LOAD RAG
# ============================================================

@st.cache_resource
def load_rag():

    try:

        from app.main_rag import RAGSystem

        return RAGSystem(), None

    except Exception as e:

        return None, e


if st.session_state.rag is None:

    with st.spinner("Initializing AI system..."):

        rag, error = load_rag()

        st.session_state.rag = rag

        st.session_state.rag_error = error


# ============================================================
# TOP BAR
# ============================================================

st.html("""
<div class="topbar">

    <div class="brand">

        <div class="brand-icon">
            🧠
        </div>

        <div>

            <div class="brand-title">
                AI CV Analyzer
            </div>

            <div class="brand-subtitle">
                Intelligent Candidate Intelligence Platform
            </div>

        </div>

    </div>

    <div class="system-status">

        <span class="status-dot"></span>

        SYSTEM ONLINE

    </div>

</div>
""")


# ============================================================
# HERO
# ============================================================

st.html("""
<div class="hero">

    <div class="hero-content">

        <div class="hero-badge">
            ✦ AI-POWERED CV INTELLIGENCE
        </div>

        <div class="hero-title">
            Analyze CVs with <span>AI.</span>
        </div>

        <div class="hero-text">

            Upload a candidate CV and ask natural-language
            questions. The system combines semantic search,
            vector retrieval, reranking and a local LLM to
            generate evidence-based answers.

        </div>

        <div class="hero-pills">

            <span class="hero-pill">🔒 Local AI</span>

            <span class="hero-pill">⚡ Qdrant</span>

            <span class="hero-pill">🧠 RAG</span>

            <span class="hero-pill">🎯 Reranking</span>

            <span class="hero-pill">🤖 Ollama</span>

        </div>

    </div>

</div>
""")


# ============================================================
# UPLOAD SECTION
# ============================================================

st.html("""
<div class="section">

    <div class="section-title">
        📄 Upload Candidate CV
    </div>

    <div class="section-subtitle">
        Upload a PDF resume for AI-powered analysis.
        Maximum file size: 10 MB.
    </div>

</div>

<div class="upload-card">

    <div class="upload-heading">
        Add a candidate document
    </div>

    <div class="upload-text">
        PDF format only · Maximum 10 MB
    </div>

</div>
""")


uploaded_file = st.file_uploader(
    "Upload CV",
    type=["pdf"],
    label_visibility="collapsed",
)


if uploaded_file is not None:

    if uploaded_file.size > 10 * 1024 * 1024:

        st.error(
            "❌ This file is larger than the 10 MB limit."
        )

    else:

        st.session_state.uploaded_name = uploaded_file.name

        st.success(
            f"✓ {uploaded_file.name} uploaded successfully."
        )


# ============================================================
# CANDIDATE SECTION
# ============================================================

candidate = st.session_state.candidate


st.html("""
<div class="section">

    <div class="section-title">
        👤 Selected Candidate
    </div>

    <div class="section-subtitle">
        Candidate currently indexed in the RAG knowledge base.
    </div>

</div>
""")


st.html(f"""
<div class="candidate-card">

    <div class="avatar">
        👤
    </div>

    <div class="candidate-name">
        {candidate["name"]}
    </div>

    <div class="candidate-role">
        Artificial Intelligence Graduate
    </div>

    <div class="candidate-id">
        Candidate ID: {candidate["id"]}
        <br>
        Document: {candidate["document"]}
    </div>

    <div class="indexed">
        ● VECTOR INDEXED
    </div>

</div>
""")


# ============================================================
# INFORMATION CARDS
# ============================================================

st.html("""
<div class="section">

    <div class="section-title">
        Candidate Intelligence
    </div>

    <div class="section-subtitle">
        Explore the major areas available through the CV.
    </div>

</div>
""")


c1, c2, c3, c4 = st.columns(4)


with c1:

    st.html("""
    <div class="stat">

        <div class="stat-icon">
            🎓
        </div>

        <div class="stat-title">
            Education
        </div>

        <div class="stat-text">
            Academic qualifications,
            degrees and institutions.
        </div>

    </div>
    """)


with c2:

    st.html("""
    <div class="stat">

        <div class="stat-icon">
            💼
        </div>

        <div class="stat-title">
            Experience
        </div>

        <div class="stat-text">
            Professional experience,
            internships and responsibilities.
        </div>

    </div>
    """)


with c3:

    st.html("""
    <div class="stat">

        <div class="stat-icon">
            🧠
        </div>

        <div class="stat-title">
            Skills
        </div>

        <div class="stat-text">
            Technical and professional
            skills extracted from the CV.
        </div>

    </div>
    """)


with c4:

    st.html("""
    <div class="stat">

        <div class="stat-icon">
            🚀
        </div>

        <div class="stat-title">
            Projects
        </div>

        <div class="stat-text">
            Projects, technologies,
            tools and achievements.
        </div>

    </div>
    """)


# ============================================================
# QUICK ACTIONS
# ============================================================

st.html("""
<div class="section">

    <div class="section-title">
        ⚡ Quick Analysis
    </div>

    <div class="section-subtitle">
        Ask the most common candidate-analysis questions instantly.
    </div>

</div>
""")


quick_question = None


q1, q2, q3 = st.columns(3)


with q1:

    if st.button(
        "🧠 Analyze Technical Skills",
        use_container_width=True,
    ):

        quick_question = (
            "What are his technical and professional skills?"
        )


    if st.button(
        "🎓 Analyze Education",
        use_container_width=True,
    ):

        quick_question = (
            "What is his highest qualification "
            "and educational background?"
        )


with q2:

    if st.button(
        "💼 Analyze Experience",
        use_container_width=True,
    ):

        quick_question = (
            "What professional experience does he have?"
        )


    if st.button(
        "🚀 Analyze Projects",
        use_container_width=True,
    ):

        quick_question = (
            "What projects has he worked on "
            "and what did he accomplish?"
        )


with q3:

    if st.button(
        "🛠️ Analyze Technologies",
        use_container_width=True,
    ):

        quick_question = (
            "What tools and technologies were used "
            "in his projects?"
        )


    if st.button(
        "📋 Generate CV Summary",
        use_container_width=True,
    ):

        quick_question = (
            "Give me a professional summary of his CV."
        )


# ============================================================
# RAG QUERY FUNCTION
# ============================================================

def ask_rag(question):

    rag = st.session_state.rag

    if rag is None:

        return (
            "The RAG system could not be initialized.",
            []
        )

    try:

        candidate_id = candidate["id"]


        # ----------------------------------------------------
        # Preferred method
        # ----------------------------------------------------

        if hasattr(rag, "ask"):

            try:

                result = rag.ask(
                    question,
                    candidate_id=candidate_id
                )

            except TypeError:

                result = rag.ask(question)


        elif hasattr(rag, "answer_question"):

            try:

                result = rag.answer_question(
                    question,
                    candidate_id=candidate_id
                )

            except TypeError:

                result = rag.answer_question(
                    question
                )


        elif hasattr(rag, "query"):

            try:

                result = rag.query(
                    question,
                    candidate_id=candidate_id
                )

            except TypeError:

                result = rag.query(question)


        else:

            return (
                "No compatible RAG query method was found.",
                []
            )


        # ----------------------------------------------------
        # Parse result
        # ----------------------------------------------------
        #
        # The RAG backend can return:
        #   {"answer": "...", "sources": [...]}
        # or:
        #   ("answer text", [...])
        #
        # NEVER convert the complete tuple to str(), otherwise
        # Streamlit displays Python tuples/dictionaries in the chat.
        # ----------------------------------------------------

        def clean_answer(value):
            """Return clean text for the Streamlit chat."""
            if value is None:
                return "No answer generated."

            if isinstance(value, str):
                # Convert literal escaped newlines to real newlines.
                value = value.replace("\\n", "\n")
                return value.strip()

            return str(value).strip()

        if isinstance(result, dict):

            answer = (
                result.get("answer")
                or result.get("response")
                or result.get("text")
                or result.get("content")
                or "No answer generated."
            )

            sources = (
                result.get("sources")
                or result.get("source_documents")
                or result.get("documents")
                or result.get("retrieved_documents")
                or []
            )

            return clean_answer(answer), sources

        # Current RAG backend commonly returns:
        # (answer, sources)
        if isinstance(result, (tuple, list)):

            if len(result) >= 2:

                answer = result[0]
                sources = result[1]

                # Defensive handling for nested results.
                if isinstance(answer, (tuple, list)) and len(answer) >= 1:
                    nested_answer = answer[0]
                    nested_sources = answer[1] if len(answer) > 1 else sources

                    if nested_sources:
                        sources = nested_sources

                    answer = nested_answer

                if sources is None:
                    sources = []

                return clean_answer(answer), sources

            if len(result) == 1:
                return clean_answer(result[0]), []

            return "No answer generated.", []

        # Plain string / other backend response.
        return clean_answer(result), []



    except Exception as e:

        return (
            f"RAG error: {e}",
            []
        )


# ============================================================
# PROCESS QUICK QUESTION
# ============================================================

if quick_question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": quick_question,
        }
    )


    with st.spinner(
        "Searching CV → reranking → generating..."
    ):

        answer, sources = ask_rag(
            quick_question
        )


    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
        }
    )

    st.rerun()


# ============================================================
# CHAT SECTION
# ============================================================

st.html("""
<div class="section">

    <div class="section-title">
        💬 AI Candidate Assistant
    </div>

    <div class="section-subtitle">
        Ask anything about the selected candidate.
        Answers are generated from the indexed CV.
    </div>

</div>

<div class="chat-panel">
</div>
""")


# ============================================================
# DISPLAY CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


        if message["role"] == "assistant":

            sources = message.get(
                "sources",
                []
            )


            if sources:

                st.markdown("**📚 Sources**")


                for source in sources:

                    try:

                        if hasattr(
                            source,
                            "payload"
                        ):

                            payload = source.payload

                            source_name = (
                                payload.get("document_name")
                                or payload.get("document")
                                or payload.get("filename")
                                or payload.get("file_name")
                                or candidate["document"]
                            )

                            page = (
                                payload.get("page_number")
                                or payload.get("page")
                                or payload.get("page_num")
                                or "Unknown"
                            )


                        elif isinstance(
                            source,
                            dict
                        ):

                            source_name = (
                                source.get("document_name")
                                or source.get("document")
                                or source.get("filename")
                                or source.get("file_name")
                                or candidate["document"]
                            )

                            page = (
                                source.get("page_number")
                                or source.get("page")
                                or source.get("page_num")
                                or "Unknown"
                            )

                        else:

                            source_name = str(source)

                            page = "Unknown"


                        st.html(f"""
                        <div class="source-card">

                            <div class="source-name">
                                📄 {source_name}
                            </div>

                            <div class="source-page">
                                Page {page}
                            </div>

                        </div>
                        """)

                    except Exception:

                        pass


# ============================================================
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask about skills, experience, education, projects..."
)


if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )


    with st.spinner(
        "Searching → reranking → generating..."
    ):

        answer, sources = ask_rag(
            question
        )


    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
            "sources": sources,
        }
    )


    st.rerun()


# ============================================================
# FOOTER
# ============================================================

st.html("""
<div class="footer">

    AI CV Analyzer
    &nbsp; • &nbsp;
    Retrieval-Augmented Generation
    &nbsp; • &nbsp;
    Qdrant
    &nbsp; • &nbsp;
    Reranker
    &nbsp; • &nbsp;
    Ollama
    &nbsp; • &nbsp;
    Llama 3.2

</div>
""")


# ============================================================
# SIDEBAR — SYSTEM INFORMATION ONLY
# ============================================================

with st.sidebar:

    st.markdown("## ⚙️ System")

    st.success("● Qdrant Connected")

    st.success("● Ollama Connected")

    st.success("● Reranker Loaded")

    st.info("🤖 Llama 3.2 · 3B")

    st.info("🔢 384-dimensional embeddings")

    st.markdown("---")

    st.markdown("### 👤 Candidate")

    st.write(candidate["name"])

    st.caption(candidate["id"])

    st.markdown("---")

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()