# ============================================================
# AI CV ANALYZER
# STREAMLIT FRONTEND
# ============================================================

import streamlit as st
from pathlib import Path
import sys
import io
import hashlib
import re
import html


# ============================================================
# PROJECT SETUP
# ============================================================

THIS_FILE = Path(__file__).resolve()


if (
    (THIS_FILE.parent / "scripts").exists()
    and (THIS_FILE.parent / "app").exists()
):
    PROJECT_ROOT = THIS_FILE.parent

elif (
    (THIS_FILE.parent.parent / "scripts").exists()
    and (THIS_FILE.parent.parent / "app").exists()
):
    PROJECT_ROOT = THIS_FILE.parent.parent

else:
    PROJECT_ROOT = THIS_FILE.parent


if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# IMPORTS
# ============================================================

from pypdf import PdfReader
from scripts.index_documents import index_single_document


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI CV Analyzer",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_CANDIDATE = {
    "name": "No CV selected",
    "id": "no_candidate",
    "document": "Upload a PDF CV to begin",
}


if "rag" not in st.session_state:
    st.session_state.rag = None


if "rag_error" not in st.session_state:
    st.session_state.rag_error = None


if "messages" not in st.session_state:
    st.session_state.messages = []


if "candidate" not in st.session_state:
    st.session_state.candidate = DEFAULT_CANDIDATE.copy()


if "uploaded_hash" not in st.session_state:
    st.session_state.uploaded_hash = None


if "indexed_hash" not in st.session_state:
    st.session_state.indexed_hash = None


if "uploaded_name" not in st.session_state:
    st.session_state.uploaded_name = None


if "indexing_error" not in st.session_state:
    st.session_state.indexing_error = None


if "last_index_result" not in st.session_state:
    st.session_state.last_index_result = None


if "selected_candidate_id" not in st.session_state:
    st.session_state.selected_candidate_id = None


# ============================================================
# HELPER
# CREATE CANDIDATE ID
# ============================================================

def make_candidate_id(filename: str) -> str:

    stem = Path(filename).stem.lower()

    stem = re.sub(
        r"[^a-z0-9]+",
        "_",
        stem
    )

    stem = stem.strip("_")

    return stem or "uploaded_cv"


# ============================================================
# HELPER
# EXTRACT CANDIDATE NAME
# ============================================================

def extract_candidate_name(
    pdf_bytes: bytes,
    filename: str
) -> str:

    fallback = Path(filename).stem

    fallback = re.sub(
        r"(?i)\b(cv|resume|curriculum[ _-]*vitae)\b",
        "",
        fallback
    )

    fallback = re.sub(
        r"[_-]+",
        " ",
        fallback
    ).strip()

    try:

        reader = PdfReader(
            io.BytesIO(pdf_bytes)
        )

        if reader.pages:

            text = (
                reader.pages[0].extract_text()
                or ""
            )

            lines = []

            for line in text.splitlines():

                cleaned = re.sub(
                    r"\s+",
                    " ",
                    line
                ).strip()

                if cleaned:
                    lines.append(cleaned)

            ignored = {
                "curriculum vitae",
                "resume",
                "cv",
                "professional summary",
                "profile",
                "education",
                "experience",
                "skills",
                "projects",
                "contact",
                "technical skills",
                "professional skills",
            }

            for line in lines[:25]:

                low = line.lower().strip(" :-")

                if low in ignored:
                    continue

                if len(line) < 3:
                    continue

                if len(line) > 80:
                    continue

                if "@" in line:
                    continue

                if "http" in low:
                    continue

                if re.search(
                    r"\d{3,}",
                    line
                ):
                    continue

                words = re.findall(
                    r"[A-Za-z][A-Za-z'’-]*",
                    line
                )

                if 2 <= len(words) <= 5:

                    return line

    except Exception:
        pass

    return fallback or "Uploaded Candidate"


# ============================================================
# GLOBAL CSS
# ============================================================

st.html(
    """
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


.block-container {
    max-width: 1450px !important;
    padding-top: 2rem !important;
    padding-bottom: 5rem !important;
}


header[data-testid="stHeader"] {
    display: none !important;
}


[data-testid="stToolbar"] {
    display: none !important;
}


[data-testid="stDecoration"] {
    display: none !important;
}


/* =========================================================
   TOP BAR
   ========================================================= */

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;

    padding: 16px 20px;
    margin-bottom: 22px;

    min-height: 80px;

    border-radius: 18px;

    background:
        linear-gradient(
            135deg,
            rgba(255,255,255,.075),
            rgba(255,255,255,.025)
        );

    border:
        1px solid rgba(255,255,255,.10);

    backdrop-filter:
        blur(18px);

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
        0 30px 80px rgba(0,0,0,.38);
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
   SECTIONS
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
   UPLOAD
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
   CANDIDATE
   ========================================================= */

.candidate-card {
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
        0 25px 60px rgba(0,0,0,.28);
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

    line-height: 1.8;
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
   INFORMATION CARDS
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
        0 18px 40px rgba(0,0,0,.22);

    transition: .2s ease;
}


.stat:hover {
    transform: translateY(-4px);

    border-color:
        rgba(96,165,250,.35);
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
   BUTTONS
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
        0 12px 25px rgba(37,99,235,.18);

    transition: .2s ease;
}


.stButton > button:hover {
    transform: translateY(-3px);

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
}


[data-testid="stChatMessage"] {
    border:
        1px solid rgba(255,255,255,.07);

    border-radius: 16px;

    background:
        rgba(255,255,255,.025);
}


/* =========================================================
   SOURCE CARD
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
"""
)


# ============================================================
# LOAD RAG SYSTEM
# ============================================================

@st.cache_resource
def load_rag():

    try:

        from app.main_rag import RAGSystem

        rag = RAGSystem()

        return rag, None

    except Exception as e:

        return None, e


# ============================================================
# GET CANDIDATES SAFELY
# ============================================================

def _candidate_id_from_name(name: str) -> str:
    """Create a stable candidate ID from a candidate name."""
    value = re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")
    return value or "candidate"


def _candidate_name_from_id(candidate_id: str) -> str:
    """Convert an ID such as zakir_hussain_cv into a readable name."""
    value = re.sub(r"(?i)_cv$", "", str(candidate_id))
    value = value.replace("_", " ").replace("-", " ").strip()
    return value.title() if value else "Unknown Candidate"


def _normalize_candidates(raw_candidates):
    """
    Normalize every candidate format into one consistent dictionary:

        {
            "candidate_id": "Candidate Name"
        }

    Supported backend formats include:
      - {"id": "name"}
      - [{"candidate_id": "...", "candidate_name": "..."}]
      - [{"id": "...", "name": "..."}]
      - ["zakir_hussain_cv"]
      - ["Zakir Hussain"]
      - [("zakir_hussain_cv", "Zakir Hussain")]
    """

    normalized = {}

    if raw_candidates is None:
        return normalized

    # --------------------------------------------------------------
    # Dictionary returned by RAG
    # --------------------------------------------------------------
    if isinstance(raw_candidates, dict):

        for key, value in raw_candidates.items():

            # Nested candidate record
            if isinstance(value, dict):

                candidate_id = (
                    value.get("candidate_id")
                    or value.get("id")
                    or value.get("candidateId")
                    or key
                )

                candidate_name = (
                    value.get("candidate_name")
                    or value.get("name")
                    or value.get("candidate")
                    or value.get("full_name")
                    or value.get("fullname")
                )

                if not candidate_name:
                    candidate_name = _candidate_name_from_id(candidate_id)

            else:
                candidate_id = key
                candidate_name = value

            if candidate_id is None:
                continue

            candidate_id = str(candidate_id).strip()

            if not candidate_id:
                continue

            candidate_name = str(candidate_name).strip()

            if not candidate_name:
                candidate_name = _candidate_name_from_id(candidate_id)

            normalized[candidate_id] = candidate_name

        return normalized

    # --------------------------------------------------------------
    # List / tuple / set returned by RAG
    # --------------------------------------------------------------
    if isinstance(raw_candidates, (list, tuple, set)):

        for item in raw_candidates:

            # Candidate record as dictionary
            if isinstance(item, dict):

                candidate_id = (
                    item.get("candidate_id")
                    or item.get("id")
                    or item.get("candidateId")
                    or item.get("document_id")
                )

                candidate_name = (
                    item.get("candidate_name")
                    or item.get("name")
                    or item.get("candidate")
                    or item.get("full_name")
                    or item.get("fullname")
                    or item.get("document_name")
                )

                if not candidate_id and candidate_name:
                    candidate_id = _candidate_id_from_name(
                        candidate_name
                    )

                if not candidate_name and candidate_id:
                    candidate_name = _candidate_name_from_id(
                        candidate_id
                    )

                if candidate_id and candidate_name:
                    normalized[str(candidate_id).strip()] = (
                        str(candidate_name).strip()
                    )

                continue

            # Candidate record as tuple/list:
            # ("zakir_hussain_cv", "Zakir Hussain")
            if isinstance(item, (list, tuple)):

                if len(item) >= 2:

                    first = str(item[0]).strip()
                    second = str(item[1]).strip()

                    # Prefer the ID-looking value as the ID.
                    if (
                        "_cv" in first.lower()
                        or re.search(r"^[a-z0-9_]+$", first.lower())
                    ):
                        candidate_id = first
                        candidate_name = second
                    else:
                        candidate_name = first
                        candidate_id = second

                    if candidate_id and candidate_name:
                        normalized[candidate_id] = candidate_name

                elif len(item) == 1:

                    item = item[0]

                else:
                    continue

                if isinstance(item, (list, tuple)):
                    continue

            # Simple string candidate
            if isinstance(item, str):

                value = item.strip()

                if not value:
                    continue

                if (
                    value.lower().endswith("_cv")
                    or (
                        "_" in value
                        and re.fullmatch(
                            r"[a-zA-Z0-9_-]+",
                            value
                        )
                    )
                ):
                    candidate_id = value
                    candidate_name = _candidate_name_from_id(value)
                else:
                    candidate_name = value
                    candidate_id = _candidate_id_from_name(value)

                normalized[candidate_id] = candidate_name
                continue

            # Simple scalar candidate
            if item is not None:

                value = str(item).strip()

                if value:
                    candidate_id = _candidate_id_from_name(value)
                    normalized[candidate_id] = value

        return normalized

    # --------------------------------------------------------------
    # Single candidate object
    # --------------------------------------------------------------
    if hasattr(raw_candidates, "__dict__"):

        data = vars(raw_candidates)

        candidate_id = (
            data.get("candidate_id")
            or data.get("id")
        )

        candidate_name = (
            data.get("candidate_name")
            or data.get("name")
        )

        if candidate_id or candidate_name:

            if not candidate_id:
                candidate_id = _candidate_id_from_name(
                    candidate_name
                )

            if not candidate_name:
                candidate_name = _candidate_name_from_id(
                    candidate_id
                )

            normalized[str(candidate_id)] = str(candidate_name)

    return normalized


def get_available_candidates():

    rag = st.session_state.rag

    if rag is None:
        return {}

    try:

        # Preferred backend API
        if hasattr(rag, "get_candidates"):

            raw_candidates = rag.get_candidates()

            candidates = _normalize_candidates(
                raw_candidates
            )

            if candidates:
                return candidates

        # ----------------------------------------------------------
        # Fallback: use the currently known candidate after upload.
        # This keeps the UI usable even if a backend candidate-list
        # method is unavailable.
        # ----------------------------------------------------------
        current = st.session_state.get(
            "candidate",
            {}
        )

        if isinstance(current, dict):

            candidate_id = current.get("id")
            candidate_name = current.get("name")

            if (
                candidate_id
                and candidate_id != "no_candidate"
                and candidate_name
            ):
                return {
                    str(candidate_id): str(candidate_name)
                }

    except Exception as e:

        print(
            f"Candidate retrieval warning: {type(e).__name__}: {e}"
        )

        # Last-resort fallback to the currently selected candidate.
        current = st.session_state.get(
            "candidate",
            {}
        )

        if isinstance(current, dict):

            candidate_id = current.get("id")
            candidate_name = current.get("name")

            if (
                candidate_id
                and candidate_id != "no_candidate"
                and candidate_name
            ):
                return {
                    str(candidate_id): str(candidate_name)
                }

    return {}


# ============================================================
# SYNCHRONIZE CANDIDATE
# ============================================================

def sync_existing_candidate():

    candidates = get_available_candidates()

    if not candidates:
        return

    current_id = (
        st.session_state
        .candidate
        .get(
            "id",
            "no_candidate"
        )
    )

    # Existing valid candidate
    if (
        current_id != "no_candidate"
        and current_id in candidates
    ):

        st.session_state.selected_candidate_id = (
            current_id
        )

        st.session_state.candidate = {
            "name": str(candidates[current_id]),
            "id": str(current_id),
            "document": "Indexed CV",
        }

        return

    # Previously selected candidate
    selected_id = (
        st.session_state.selected_candidate_id
    )

    if (
        selected_id
        and selected_id in candidates
    ):

        st.session_state.candidate = {
            "name": str(
                candidates[selected_id]
            ),
            "id": str(selected_id),
            "document": "Indexed CV",
        }

        return

    # Otherwise use first candidate
    first_id = next(
        iter(candidates)
    )

    st.session_state.selected_candidate_id = (
        first_id
    )

    st.session_state.candidate = {
        "name": str(
            candidates[first_id]
        ),
        "id": str(first_id),
        "document": "Indexed CV",
    }


# ============================================================
# INITIALIZE RAG
# ============================================================

if st.session_state.rag is None:

    with st.spinner(
        "Initializing AI system..."
    ):

        rag, error = load_rag()

        st.session_state.rag = rag
        st.session_state.rag_error = error

        if rag is not None:
            sync_existing_candidate()


# ============================================================
# TOP BAR
# ============================================================

st.html(
    """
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
"""
)


# ============================================================
# HERO
# ============================================================

st.html(
    """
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
            vector retrieval, reranking and Gemini AI
            to generate evidence-based answers.

        </div>

        <div class="hero-pills">

            <span class="hero-pill">
                🔒 Local AI
            </span>

            <span class="hero-pill">
                ⚡ Qdrant
            </span>

            <span class="hero-pill">
                🧠 RAG
            </span>

            <span class="hero-pill">
                🎯 Reranking
            </span>

            <span class="hero-pill">
                ✨ Gemini 3.6 Flash
            </span>

        </div>

    </div>

</div>
"""
)


# ============================================================
# UPLOAD SECTION
# ============================================================

st.html(
    """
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
"""
)


# ============================================================
# FILE UPLOADER
# ============================================================

uploaded_file = st.file_uploader(
    "Upload CV",
    type=["pdf"],
    label_visibility="collapsed",
)


# ============================================================
# PROCESS UPLOADED PDF
# ============================================================

if uploaded_file is not None:

    if uploaded_file.size > 10 * 1024 * 1024:

        st.error(
            "❌ This file is larger than the 10 MB limit."
        )

    else:

        pdf_bytes = uploaded_file.getvalue()

        file_hash = hashlib.sha256(
            pdf_bytes
        ).hexdigest()

        st.session_state.uploaded_name = (
            uploaded_file.name
        )

        st.session_state.uploaded_hash = (
            file_hash
        )

        # ----------------------------------------------------
        # INDEX ONLY WHEN NEW FILE IS DETECTED
        # ----------------------------------------------------

        if (
            st.session_state.indexed_hash
            != file_hash
        ):

            candidate_name = (
                extract_candidate_name(
                    pdf_bytes,
                    uploaded_file.name
                )
            )

            candidate_id = (
                make_candidate_id(
                    uploaded_file.name
                )
            )

            st.session_state.candidate = {
                "name": candidate_name,
                "id": candidate_id,
                "document": uploaded_file.name,
            }

            st.session_state.selected_candidate_id = (
                candidate_id
            )

            st.session_state.indexing_error = None

            upload_dir = (
                PROJECT_ROOT
                / "data"
                / "_streamlit_input"
            )

            upload_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            upload_path = (
                upload_dir
                / uploaded_file.name
            )

            try:

                upload_path.write_bytes(
                    pdf_bytes
                )

                with st.spinner(
                    "Indexing CV → creating embeddings → storing in Qdrant..."
                ):

                    result = index_single_document(
                        str(upload_path)
                    )

                # ------------------------------------------------
                # PROCESS INDEXING RESULT
                # ------------------------------------------------

                if isinstance(result, dict):

                    chunks = result.get(
                        "chunks",
                        result.get(
                            "vectors",
                            0
                        )
                    )

                    returned_candidate_id = (
                        result.get(
                            "candidate_id"
                        )
                    )

                    returned_candidate_name = (
                        result.get(
                            "candidate_name"
                        )
                    )

                    if returned_candidate_id:

                        st.session_state.candidate[
                            "id"
                        ] = str(
                            returned_candidate_id
                        )

                        st.session_state.selected_candidate_id = (
                            str(returned_candidate_id)
                        )

                    if returned_candidate_name:

                        st.session_state.candidate[
                            "name"
                        ] = str(
                            returned_candidate_name
                        )

                else:

                    chunks = 0

                # ------------------------------------------------
                # SUCCESS
                # ------------------------------------------------

                st.session_state.indexed_hash = (
                    file_hash
                )

                st.session_state.indexing_error = None

                st.session_state.messages = []

                st.session_state.last_index_result = (
                    result
                )

                if chunks:

                    st.success(
                        f"✓ {uploaded_file.name} "
                        f"indexed successfully. "
                        f"{chunks} chunks/vectors added "
                        f"to Qdrant."
                    )

                else:

                    st.success(
                        f"✓ {uploaded_file.name} "
                        "indexed successfully."
                    )

                # Refresh candidate list after indexing
                sync_existing_candidate()

            except Exception as e:

                st.session_state.indexing_error = (
                    str(e)
                )

                st.error(
                    "❌ Could not index this CV.\n\n"
                    f"Details: {e}"
                )

            finally:

                try:

                    if upload_path.exists():
                        upload_path.unlink()

                except Exception:
                    pass

        elif st.session_state.indexing_error:

            st.error(
                "❌ The uploaded CV could not be indexed.\n\n"
                f"Details: "
                f"{st.session_state.indexing_error}"
            )

        else:

            st.success(
                f"✓ {uploaded_file.name} "
                "is ready for analysis."
            )


# ============================================================
# AVAILABLE CANDIDATES
# ============================================================

available_candidates = (
    get_available_candidates()
)

# Keep the currently selected candidate synchronized with Qdrant/RAG.
if available_candidates:
    sync_existing_candidate()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "## ⚙️ System"
    )

    if st.session_state.rag is not None:

        st.success(
            "● Qdrant Connected"
        )

        st.success(
            "● Gemini Connected"
        )

        st.success(
            "● Reranker Loaded"
        )

    else:

        st.error(
            "● RAG System Offline"
        )

        if st.session_state.rag_error:

            st.caption(
                str(
                    st.session_state.rag_error
                )
            )

    st.info(
        "✨ Gemini 3.6 Flash"
    )

    st.info(
        "🔢 384-dimensional embeddings"
    )

    st.markdown("---")


    # ========================================================
    # CANDIDATE SELECTOR
    # ========================================================

    st.markdown(
        "### 👤 Candidate"
    )

    if available_candidates:

        candidate_ids = list(
            available_candidates.keys()
        )

        current_id = (
            st.session_state
            .candidate
            .get(
                "id",
                "no_candidate"
            )
        )

        if current_id not in candidate_ids:
            current_id = candidate_ids[0]

        selected_id = st.selectbox(
            "Select candidate",
            candidate_ids,
            index=candidate_ids.index(
                current_id
            ),
            format_func=lambda cid: str(
                available_candidates.get(
                    cid,
                    cid
                )
            ),
            key="candidate_selector",
        )

        if selected_id != (
            st.session_state
            .candidate
            .get(
                "id",
                "no_candidate"
            )
        ):

            st.session_state.candidate = {
                "name": str(
                    available_candidates.get(
                        selected_id,
                        _candidate_name_from_id(
                            selected_id
                        )
                    )
                ),
                "id": str(selected_id),
                "document": "Indexed CV",
            }

            st.session_state.selected_candidate_id = (
                str(selected_id)
            )

            st.session_state.messages = []

            st.rerun()

    else:

        st.caption(
            "No indexed candidates."
        )

    st.markdown("---")


    # ========================================================
    # VECTOR COUNT
    # ========================================================

    if st.session_state.rag is not None:

        try:

            rag = st.session_state.rag

            if hasattr(
                rag,
                "vector_store"
            ):

                count = (
                    rag
                    .vector_store
                    .count_vectors()
                )

                st.metric(
                    "Indexed Vectors",
                    count
                )

        except Exception:
            pass


    st.markdown("---")


    # ========================================================
    # CLEAR CHAT
    # ========================================================

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# ============================================================
# CURRENT CANDIDATE
# ============================================================

candidate = st.session_state.candidate


# ============================================================
# CANDIDATE SECTION
# ============================================================

st.html(
    """
<div class="section">

    <div class="section-title">
        👤 Selected Candidate
    </div>

    <div class="section-subtitle">
        Candidate currently indexed in the
        RAG knowledge base.
    </div>

</div>
"""
)


safe_candidate_name = html.escape(
    str(
        candidate.get(
            "name",
            "Unknown"
        )
    )
)


safe_candidate_id = html.escape(
    str(
        candidate.get(
            "id",
            "Unknown"
        )
    )
)


safe_document = html.escape(
    str(
        candidate.get(
            "document",
            "Unknown"
        )
    )
)


role = (
    "Indexed candidate"
    if candidate.get("id") != "no_candidate"
    else "No CV selected"
)


st.html(
    f"""
<div class="candidate-card">

    <div class="avatar">
        👤
    </div>

    <div class="candidate-name">
        {safe_candidate_name}
    </div>

    <div class="candidate-role">
        {role}
    </div>

    <div class="candidate-id">

        Candidate ID:
        {safe_candidate_id}

        <br>

        Document:
        {safe_document}

    </div>

    <div class="indexed">
        ● VECTOR INDEXED
    </div>

</div>
"""
)


# ============================================================
# INFORMATION CARDS
# ============================================================

st.html(
    """
<div class="section">

    <div class="section-title">
        Candidate Intelligence
    </div>

    <div class="section-subtitle">
        Explore the major areas available
        through the CV.
    </div>

</div>
"""
)


c1, c2, c3, c4 = st.columns(4)


with c1:

    st.html(
        """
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
"""
    )


with c2:

    st.html(
        """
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
"""
    )


with c3:

    st.html(
        """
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
"""
    )


with c4:

    st.html(
        """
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
"""
    )


# ============================================================
# QUICK ANALYSIS
# ============================================================

st.html(
    """
<div class="section">

    <div class="section-title">
        ⚡ Quick Analysis
    </div>

    <div class="section-subtitle">
        Ask the most common candidate-analysis
        questions instantly.
    </div>

</div>
"""
)


quick_question = None


buttons_disabled = (
    candidate.get("id") == "no_candidate"
)


q1, q2, q3 = st.columns(3)


with q1:

    if st.button(
        "🧠 Analyze Technical Skills",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "What are the candidate's "
            "technical and professional skills?"
        )


    if st.button(
        "🎓 Analyze Education",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "What is the candidate's "
            "highest qualification and "
            "educational background?"
        )


with q2:

    if st.button(
        "💼 Analyze Experience",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "What professional experience "
            "does the candidate have?"
        )


    if st.button(
        "🚀 Analyze Projects",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "What projects has the candidate "
            "worked on and what did the "
            "candidate accomplish?"
        )


with q3:

    if st.button(
        "🛠️ Analyze Technologies",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "What tools and technologies "
            "were used in the candidate's "
            "projects?"
        )


    if st.button(
        "📋 Generate CV Summary",
        use_container_width=True,
        disabled=buttons_disabled,
    ):

        quick_question = (
            "Give me a professional summary "
            "of the candidate's CV."
        )


# ============================================================
# NORMALIZE RAG RESULT
# ============================================================

def normalize_rag_result(result):

    # --------------------------------------------------------
    # Dictionary
    # --------------------------------------------------------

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

        return (
            str(answer).strip(),
            sources
        )


    # --------------------------------------------------------
    # Tuple / list
    # --------------------------------------------------------

    if isinstance(
        result,
        (tuple, list)
    ):

        if len(result) >= 2:

            answer = result[0]

            sources = result[1]

            if answer is None:
                answer = "No answer generated."

            if sources is None:
                sources = []

            return (
                str(answer).strip(),
                sources
            )


        if len(result) == 1:

            return (
                str(
                    result[0]
                ).strip(),
                []
            )


        return (
            "No answer generated.",
            []
        )


    # --------------------------------------------------------
    # Plain text
    # --------------------------------------------------------

    if result is None:

        return (
            "No answer generated.",
            []
        )


    return (
        str(result).strip(),
        []
    )


# ============================================================
# ASK RAG
# ============================================================

def ask_rag(question):

    rag = st.session_state.rag

    if rag is None:

        return (
            "The RAG system could not be initialized.",
            []
        )


    candidate_id = (
        st.session_state
        .candidate
        .get(
            "id",
            "no_candidate"
        )
    )


    if candidate_id == "no_candidate":

        return (
            "Please upload and index a CV "
            "before asking questions.",
            []
        )


    question = str(
        question
    ).strip()


    if not question:

        return (
            "Please enter a question.",
            []
        )


    try:

        print()
        print("=" * 60)
        print("STREAMLIT RAG QUERY")
        print("=" * 60)

        print(
            "Candidate:",
            candidate_id
        )

        print(
            "Question:",
            question
        )


        # ----------------------------------------------------
        # PRIMARY RAG API
        # ----------------------------------------------------

        if hasattr(
            rag,
            "ask"
        ):

            result = rag.ask(
                question,
                candidate_id=candidate_id
            )


        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        elif hasattr(
            rag,
            "answer_question"
        ):

            try:

                result = rag.answer_question(
                    question,
                    candidate_id=candidate_id
                )

            except TypeError:

                result = rag.answer_question(
                    question
                )


        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        elif hasattr(
            rag,
            "query"
        ):

            try:

                result = rag.query(
                    question,
                    candidate_id=candidate_id
                )

            except TypeError:

                result = rag.query(
                    question
                )


        else:

            return (
                "No compatible RAG query "
                "method was found.",
                []
            )


        answer, sources = (
            normalize_rag_result(
                result
            )
        )


        print(
            "Answer generated."
        )


        return (
            answer,
            sources
        )


    except Exception as e:

        print()
        print("RAG ERROR:")
        print(
            type(e).__name__,
            str(e)
        )

        return (
            f"RAG error: {e}",
            []
        )


# ============================================================
# DISPLAY SOURCES
# ============================================================

def display_sources(sources):

    if sources is None:
        return

    if not isinstance(
        sources,
        (list, tuple)
    ):
        sources = [sources]

    if not sources:
        return

    st.markdown(
        "**📚 Sources**"
    )

    seen = set()

    current_candidate = st.session_state.get(
        "candidate",
        {}
    )

    if not isinstance(current_candidate, dict):
        current_candidate = {}

    default_document = current_candidate.get(
        "document",
        "Unknown document"
    )

    for source in sources:

        try:

            source_name = default_document
            page = "Unknown"
            score = None

            # ------------------------------------------------------
            # QDRANT ScoredPoint
            # ------------------------------------------------------
            if hasattr(
                source,
                "payload"
            ):

                payload = (
                    source.payload
                    or {}
                )

                if not isinstance(
                    payload,
                    dict
                ):
                    payload = {}

                source_name = (
                    payload.get("filename")
                    or payload.get("document_name")
                    or payload.get("document")
                    or default_document
                )

                page = (
                    payload.get("page_number")
                )

                if page is None:
                    page = payload.get("page")

                if page is None:
                    page = "Unknown"

                score = getattr(
                    source,
                    "score",
                    None
                )

            # ------------------------------------------------------
            # Dictionary source
            # ------------------------------------------------------
            elif isinstance(
                source,
                dict
            ):

                source_name = (
                    source.get("filename")
                    or source.get("document_name")
                    or source.get("document")
                    or source.get("source")
                    or default_document
                )

                page = (
                    source.get("page_number")
                    if source.get("page_number") is not None
                    else source.get("page")
                )

                if page is None:
                    page = "Unknown"

                score = source.get("score")

            # ------------------------------------------------------
            # Object with useful attributes
            # ------------------------------------------------------
            else:

                source_name = (
                    getattr(source, "filename", None)
                    or getattr(source, "document_name", None)
                    or getattr(source, "document", None)
                    or default_document
                )

                page = (
                    getattr(source, "page_number", None)
                    or getattr(source, "page", None)
                    or "Unknown"
                )

                score = getattr(
                    source,
                    "score",
                    None
                )

            # ------------------------------------------------------
            # Duplicate removal
            # ------------------------------------------------------
            source_key = (
                str(source_name),
                str(page)
            )

            if source_key in seen:
                continue

            seen.add(
                source_key
            )

            # ------------------------------------------------------
            # Score
            # ------------------------------------------------------
            score_text = ""

            if score is not None:

                try:

                    score_text = (
                        f" · Relevance: "
                        f"{float(score):.3f}"
                    )

                except Exception:
                    pass

            safe_name = html.escape(
                str(source_name)
            )

            safe_page = html.escape(
                str(page)
            )

            st.html(
                f"""
<div class="source-card">

    <div class="source-name">
        📄 {safe_name}
    </div>

    <div class="source-page">
        Page {safe_page}
        {score_text}
    </div>

</div>
"""
            )

        except Exception as e:

            print(
                f"Source display error: "
                f"{type(e).__name__}: {e}"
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

st.html(
    """
<div class="section">

    <div class="section-title">
        💬 AI Candidate Assistant
    </div>

    <div class="section-subtitle">
        Ask anything about the selected candidate.
        Answers are generated from the indexed CV.
    </div>

</div>
"""
)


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


        if (
            message["role"]
            == "assistant"
        ):

            display_sources(
                message.get(
                    "sources",
                    []
                )
            )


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

st.html(
    """
<div class="footer">

    AI CV Analyzer
    &nbsp; • &nbsp;
    Retrieval-Augmented Generation
    &nbsp; • &nbsp;
    Qdrant
    &nbsp; • &nbsp;
    CrossEncoder Reranker
    &nbsp; • &nbsp;
    Gemini
    &nbsp; • &nbsp;
    Gemini 3.6 Flash

</div>
"""
)