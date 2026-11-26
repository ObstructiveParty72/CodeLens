import os
import sys
import json
import datetime
import html
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
import streamlit as st

load_dotenv(override=True)

# ── Constants ─────────────────────────────────────────────────────────────────
HISTORY_FILE = PROJECT_ROOT / "data" / "history.json"
HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
AUTH_FILE = PROJECT_ROOT / "data" / "auth_profile.json"

# ── Cached Resources (loaded ONCE per process) ────────────────────────────────
@st.cache_resource(show_spinner="Connecting to vector store...")
def get_qdrant_client():
    from vector_store.qdrant_store import QdrantStore
    return QdrantStore().client



from ingestion.indexer import RepositoryIndexer, sanitize_collection_name
from retrieval.rag_pipeline import RAGPipeline
from vector_store.qdrant_store import QdrantStore

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CodeLens AI - Codebase Intelligence",
    page_icon="CL",
    layout="wide",
    initial_sidebar_state="expanded"
)

try:
    _client = get_qdrant_client()
    _client_error = None
except Exception as exc:
    _client = None
    _client_error = f"Vector database unavailable: {type(exc).__name__}: {exc}"

# ══════════════════════════════════════════════════════════════════════════════
# ROSE GOLD EDITORIAL WORKBENCH DESIGN SYSTEM
# ══════════════════════════════════════════════════════════════════════════════
theme_css = (Path(__file__).resolve().parent / "styles" / "theme.css").read_text(encoding="utf-8")
st.markdown(f"<style>{theme_css}</style>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# AUTHENTICATION & SINGLE PROFILE PERSISTENCE
# ══════════════════════════════════════════════════════════════════════════════
DEFAULT_DEMO_USER = {
    "email": "demo@codelens.ai",
    "name": "Demo Engineer",
    "role": "Lead Architect",
    "user_type": "demo",
    "is_guest": False,
    "remember_me": True
}

from ui.services.auth import (
    load_auth_profile as _load_auth_profile,
    save_auth_profile as _save_auth_profile,
    hash_password, verify_password,
    clear_auth_profile as _clear_auth_profile,
    get_user_initials,
)

def load_auth_profile():
    return _load_auth_profile(AUTH_FILE)

def save_auth_profile(profile_data):
    return _save_auth_profile(profile_data, AUTH_FILE)

def clear_auth_profile():
    return _clear_auth_profile(AUTH_FILE)


# Initialize Authentication State
saved_profile = load_auth_profile()
if "authenticated" not in st.session_state:
    if saved_profile and saved_profile.get("remember_me"):
        st.session_state.authenticated = True
        st.session_state.user = saved_profile
    else:
        st.session_state.authenticated = False
        st.session_state.user = None


# ══════════════════════════════════════════════════════════════════════════════
# DEMO LOGIN + GUEST ACCESS PORTAL (SHOWN WHEN NOT AUTHENTICATED)
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.get("authenticated", False):
    st.markdown("""
    <div style='margin-bottom: 1.8rem; text-align: left;'>
        <div style='display:inline-flex; align-items:center; gap:0.6rem; margin-bottom: 0.6rem;'>
            <div style='width: 36px; height: 36px; border-radius: 8px; background: #382d30; color: #ffffff; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; font-weight: 800; font-family: "JetBrains Mono", monospace;'>
                CL
            </div>
            <span style='font-size: 0.72rem; color: #907f82; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;'>CODELENS AI WORKBENCH</span>
        </div>
        <h1 style='font-size: 2.2rem; font-weight: 800; color: #382d30; letter-spacing: -0.04em; margin: 0 0 0.4rem;'>
            Access Codebase Intelligence
        </h1>
        <p style='color: #907f82; font-size: 0.95rem; margin: 0;'>
            Sign in with your email and password, launch instant Demo access, or explore as Guest. Your single profile and login details can be saved locally.
        </p>
    </div>
    """, unsafe_allow_html=True)

    auth_l, auth_r = st.columns([1.1, 1.3])

    with auth_l:
        st.markdown("<div class='sec-title'>Fast Instant Access</div>", unsafe_allow_html=True)

        # Demo Account Card
        st.markdown("""
        <div class='bento-card' style='margin-bottom: 1rem; border-left: 3px solid #382d30;'>
            <div style='display:flex; justify-content:space-between; align-items:center;'>
                <div style='font-weight: 800; font-size: 0.95rem; color: #382d30;'>Demo Account</div>
                <span class='chip-pill' style='font-size:0.65rem;'>PRE-CONFIGURED</span>
            </div>
            <div style='font-size: 0.82rem; color: #65575a; margin: 0.5rem 0 0.8rem; line-height: 1.6;'>
                Email: <code style='color:#382d30;'>demo@codelens.ai</code><br>
                Password: <code style='color:#382d30;'>codelens-demo</code> (demo only)<br>
                Role: <b>Lead Architect</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Instant Demo Sign In", key="btn_instant_demo", use_container_width=True):
            st.session_state.authenticated = True
            st.session_state.user = DEFAULT_DEMO_USER.copy()
            save_auth_profile(DEFAULT_DEMO_USER)
            st.rerun()

        st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

        # Guest Access Card
        st.markdown("""
        <div class='bento-card' style='margin-bottom: 1rem; border-left: 3px solid #907f82;'>
            <div style='display:flex; justify-content:space-between; align-items:center;'>
                <div style='font-weight: 800; font-size: 0.95rem; color: #382d30;'>Guest Access</div>
                <span class='chip-pill' style='font-size:0.65rem;'>SANDBOX</span>
            </div>
            <div style='font-size: 0.82rem; color: #65575a; margin: 0.5rem 0 0.8rem; line-height: 1.6;'>
                Explore full codebase intelligence and RAG reasoning without persistent credentials.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Continue as Guest", key="btn_guest_access", use_container_width=True, type="secondary"):
            guest_user = {
                "email": "guest@codelens.ai",
                "name": "Guest Explorer",
                "role": "Guest Sandbox",
                "user_type": "guest",
                "is_guest": True,
                "remember_me": False
            }
            st.session_state.authenticated = True
            st.session_state.user = guest_user
            st.rerun()

    with auth_r:
        st.markdown("<div class='sec-title'>Credential Sign In & Profile Setup</div>", unsafe_allow_html=True)
        st.markdown("<div class='bento-card'>", unsafe_allow_html=True)

        init_email = saved_profile.get("email", "") if saved_profile else ""
        init_pass = ""
        init_name = saved_profile.get("name", "") if saved_profile else ""

        with st.form("auth_login_form", clear_on_submit=False):
            f_email = st.text_input("Email Address", value=init_email, placeholder="engineer@organization.com")
            f_pass = st.text_input("Password", value=init_pass, type="password", placeholder="Enter your password")
            f_name = st.text_input("Display Name (for your single profile)", value=init_name, placeholder="Your Name or Alias")
            f_remember = st.checkbox("Remember login details and single profile on this device", value=True)

            st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
            submitted_login = st.form_submit_button("Sign In / Save Profile", use_container_width=True)

        if submitted_login:
            if not f_email.strip() or not f_pass.strip():
                st.warning("Please provide both email and password to proceed.")
            else:
                email_clean = f_email.strip()
                pass_clean = f_pass.strip()

                if email_clean.lower() == "demo@codelens.ai" and pass_clean == "codelens-demo":
                    profile = DEFAULT_DEMO_USER.copy()
                    profile["remember_me"] = f_remember
                elif saved_profile and saved_profile.get("email", "").lower() == email_clean.lower():
                    if not saved_profile.get("password_hash") or not verify_password(pass_clean, saved_profile.get("password_salt", ""), saved_profile["password_hash"]):
                        st.error("Incorrect password. Use the password chosen when this local profile was created.")
                        st.stop()
                    profile = saved_profile.copy()
                    profile["remember_me"] = f_remember
                elif saved_profile:
                    st.error("A different local profile already exists. Sign in with that profile or clear the local profile from this device.")
                    st.stop()
                else:
                    if len(pass_clean) < 10:
                        st.warning("Choose a password with at least 10 characters.")
                        st.stop()
                    salt, password_hash = hash_password(pass_clean)
                    name_clean = f_name.strip() or email_clean.split("@")[0].capitalize()
                    profile = {
                        "email": email_clean, "password_salt": salt, "password_hash": password_hash,
                        "name": name_clean, "role": "Software Engineer", "user_type": "member",
                        "is_guest": False, "remember_me": f_remember,
                        "last_login": datetime.datetime.now().strftime("%b %d, %Y %H:%M")
                    }

                if f_remember:
                    save_auth_profile(profile)
                else:
                    clear_auth_profile()
                st.session_state.authenticated = True
                st.session_state.user = profile
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    # Stop rendering the rest of the application until authenticated
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# HISTORY HELPERS
# ══════════════════════════════════════════════════════════════════════════════
from ui.services.history import (
    load_history as _load_history, save_history as _save_history,
    add_project as _add_project, add_qa as _add_qa,
)

def load_history():
    return _load_history(HISTORY_FILE)

def save_history(history):
    return _save_history(history, HISTORY_FILE)

def add_project(history, repo, collection, files, chunks):
    return _add_project(history, repo, collection, files, chunks, HISTORY_FILE)

def add_qa(history, collection, question, answer):
    return _add_qa(history, collection, question, answer, HISTORY_FILE)


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE (AUTHENTICATED SESSION)
# ══════════════════════════════════════════════════════════════════════════════
PAGES = ["Dashboard", "Index", "Ask", "Code Explorer", "Architecture", "Code Review", "Jobs", "History", "Settings", "About"]

defaults = {
    "page": "Dashboard",
    "history": load_history(),
    "chat": [],
    "collection": None,
    "dark_code": False,
    "top_k": 5,
    "nav_history": [],
    "_last_page": "Dashboard",
    "q_preset": "",
    "repository_path": None,
    "review_file": None,
    "review_result": None
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

H = st.session_state.history
SS = st.session_state

if SS.page != SS._last_page:
    SS.nav_history.append(SS._last_page)
    SS.nav_history = SS.nav_history[-30:]
    SS._last_page = SS.page

def navigate_back():
    if SS.nav_history:
        previous_page = SS.nav_history.pop()
        SS.page = previous_page
        SS._last_page = previous_page


# ══════════════════════════════════════════════════════════════════════════════
# ENV / CONFIG
# ══════════════════════════════════════════════════════════════════════════════
GROQ_KEY = os.getenv("GROQ_API_KEY", "").strip()
QDRANT_URL = os.getenv("QDRANT_URL", "local").strip()

has_groq = bool(GROQ_KEY)
is_local_q = QDRANT_URL.lower() in ("local", ":memory:", "") or "your-cluster-url" in QDRANT_URL

# Llama 3.1 8B Instant was retired on Groq for standard access in August 2026.
# Keep the supported replacement first and default to it.
GROQ_MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"]

try:
    _store = QdrantStore(client=_client) if _client is not None else QdrantStore()
    COLLECTIONS = _store.list_collections()
except Exception as exc:
    COLLECTIONS = []
    _client_error = f"Vector database unavailable: {type(exc).__name__}: {exc}"


# ══════════════════════════════════════════════════════════════════════════════
# MINIMALIST MONOCHROME SIDEBAR WITH USER PROFILE BADGE
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    if _client_error:
        st.warning(_client_error)
    # Clean Brand Block
    st.markdown("""
    <div style="padding: 1.1rem 0.6rem 0.75rem; border-bottom: 1px solid #e8dcd9;">
        <div style="display:flex; align-items:center; gap: 0.75rem;">
            <div style="width: 34px; height: 34px; border-radius: 8px; background: #382d30; color: #ffffff; display: flex; align-items: center; justify-content: center; font-size: 0.82rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; letter-spacing: -0.05em;">
                CL
            </div>
            <div>
                <div style="font-size: 1.02rem; font-weight: 800; color: #382d30; letter-spacing: -0.03em;">CodeLens AI</div>
                <div style="font-size: 0.65rem; color: #907f82; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;">AST &bull; RAG REASONING</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # User Profile Block
    curr_user = st.session_state.get("user") or {}
    u_name = html.escape(str(curr_user.get("name", "Active User")))
    u_email = html.escape(str(curr_user.get("email", "user@codelens.ai")))
    u_is_guest = curr_user.get("is_guest", False)
    u_is_demo = (curr_user.get("user_type") == "demo")
    u_badge = "DEMO USER" if u_is_demo else ("GUEST ACCESS" if u_is_guest else "SAVED PROFILE")
    u_initials = html.escape(get_user_initials(u_name or u_email))

    st.markdown(f"""
    <div style="margin: 0.7rem 0.4rem 0.5rem; padding: 0.75rem 0.85rem; background: #f7f2ef; border: 1px solid #e8dcd9; border-radius: 9px; display: flex; align-items: center; gap: 0.65rem;">
        <div style="width: 32px; height: 32px; border-radius: 8px; background: #382d30; color: #ffffff; display: flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; flex-shrink: 0;">
            {u_initials}
        </div>
        <div style="overflow: hidden; flex: 1;">
            <div style="font-size: 0.82rem; font-weight: 700; color: #382d30; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{u_name}</div>
            <div style="font-size: 0.68rem; color: #907f82; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{u_email}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    prof_col1, prof_col2 = st.columns([1.2, 1])
    with prof_col1:
        st.markdown(f"<div style='padding-top:0.3rem;'><span class='chip-pill' style='font-size:0.62rem; padding:0.18rem 0.45rem;'>{u_badge}</span></div>", unsafe_allow_html=True)
    with prof_col2:
        if st.button("Sign Out", key="sb_btn_signout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.rerun()

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    # Single compact navigation control.
    st.markdown("<div style='padding: 0.2rem 0.6rem 0.4rem; font-size: 0.68rem; color: #907f82; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em;'>WORKBENCH</div>", unsafe_allow_html=True)
    if st.session_state.get("sidebar_page") != SS.page:
        st.session_state["sidebar_page"] = SS.page
    selected_page = st.radio(
        "Workbench navigation",
        PAGES,
        index=PAGES.index(SS.page) if SS.page in PAGES else 0,
        label_visibility="collapsed",
        key="sidebar_page",
    )
    if selected_page != SS.page:
        SS.page = selected_page
        st.rerun()

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    # Active Collection HUD Card
    st.markdown("<div style='padding: 0.2rem 0.6rem 0.4rem; font-size: 0.68rem; color: #907f82; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; border-top: 1px solid #e8dcd9; padding-top: 0.8rem;'>ACTIVE KNOWLEDGE BASE</div>", unsafe_allow_html=True)
    if SS.collection:
        st.markdown(f"""
        <div style='margin: 0.2rem 0.4rem 0.5rem; padding: 0.8rem 0.95rem; background: #f7f2ef; border: 1px solid #d9c4c1; border-radius: 9px;'>
            <div style='display:flex; align-items:center; justify-content:space-between; margin-bottom: 0.25rem;'>
                <span style='font-size: 0.65rem; color: #65575a; font-weight: 700; letter-spacing: 0.08em;'>MOUNTED REPO</span>
                <span class='dot-indicator green'></span>
            </div>
            <div style='font-size: 0.85rem; color: #382d30; font-family: "JetBrains Mono", monospace; font-weight: 700; word-break: break-all;'>
                {SS.collection}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='margin: 0.2rem 0.4rem 0.5rem; padding: 0.75rem 0.9rem; background: #f7f2ef; border: 1px dashed #d9c4c1; border-radius: 8px; color: #907f82; font-size: 0.78rem;'>
            No repository mounted.<br><span style='color:#382d30; font-weight:600;'>Index or switch below.</span>
        </div>
        """, unsafe_allow_html=True)

    # Collection switcher dropdown
    if COLLECTIONS:
        opts = ["-- Select / Switch Repository --"] + COLLECTIONS
        selected_idx = (opts.index(SS.collection) if SS.collection in opts else 0)
        picked = st.selectbox("Mount Collection", opts, index=selected_idx, label_visibility="collapsed", key="sb_coll_pick")
        if picked != "-- Select / Switch Repository --" and picked != SS.collection:
            SS.collection = picked
            SS.chat = []
            st.rerun()

    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    # Live Engine Telemetry
    st.markdown("<div style='padding: 0.2rem 0.6rem 0.4rem; font-size: 0.68rem; color: #907f82; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; border-top: 1px solid #e8dcd9; padding-top: 0.8rem;'>ENGINE TELEMETRY</div>", unsafe_allow_html=True)
    def dot_html(status):
        return "<span class='dot-indicator green'></span>" if status else "<span class='dot-indicator red'></span>"

    st.markdown(f"""
    <div style='padding: 0.3rem 0.6rem; font-size: 0.78rem; color: #65575a; line-height: 2;'>
        <div>{dot_html(has_groq)} Groq API <span style='float:right; color:#907f82; font-weight:600;'>{"READY" if has_groq else "NO KEY"}</span></div>
        <div><span class='dot-indicator amber'></span> Model <span style='float:right; color:#382d30; font-weight:600;'>Groq LLM</span></div>
        <div><span class='dot-indicator indigo'></span> Vector Store <span style='float:right; color:#382d30; font-weight:600;'>{("Embedded" if is_local_q else "Cloud")}</span></div>
        <div><span class='dot-indicator green'></span> Repositories <span style='float:right; color:#a66d75; font-weight:600;'>{len(COLLECTIONS)} active</span></div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TOP COMMAND BAR & NICHE ASYMMETRIC HEADER
# ══════════════════════════════════════════════════════════════════════════════
page = SS.page
# Recover the local repository path from the selected project's history entry.
if SS.collection:
    active_project = next((p for p in H.get("projects", []) if p.get("collection") == SS.collection), None)
    if active_project:
        SS.repository_path = active_project.get("repo")
active_repository = SS.repository_path

top_c1, top_c2, top_c3 = st.columns([1.2, 5.8, 3])
with top_c1:
    if SS.nav_history and page != "Dashboard":
        if st.button("<- Back", key="top_nav_back", use_container_width=True):
            navigate_back()
            st.rerun()
with top_c2:
    st.markdown(f"""
    <div style='padding: 0.45rem 0; display:flex; align-items:center; gap: 0.6rem;'>
        <span style='color: #907f82; font-size: 0.75rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;'>CODELENS</span>
        <span style='color: #d9c4c1;'>/</span>
        <span style='color: #382d30; font-size: 0.75rem; font-weight: 800; letter-spacing: 0.1em; text-transform: uppercase;'>{page}</span>
    </div>
    """, unsafe_allow_html=True)
with top_c3:
    if SS.collection:
        st.markdown(f"""
        <div style='text-align: right; padding: 0.35rem 0;'>
            <span class='chip-pill'>
                <span class='dot-indicator green' style='margin-right:4px;'></span>
                MOUNTED: {html.escape(str(SS.collection))}
            </span>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD (BENTO GRID ARCHITECTURE · WHITE THEME)
# ══════════════════════════════════════════════════════════════════════════════
if page == 'Dashboard':
    from ui.pages.dashboard import render
    render(globals())
elif page == 'Index':
    from ui.pages.index import render
    render(globals())
elif page == 'Ask':
    from ui.pages.ask import render
    render(globals())
elif page == 'History':
    from ui.pages.history import render
    render(globals())
elif page == 'Settings':
    from ui.pages.settings import render
    render(globals())
elif page == 'About':
    from ui.pages.about import render
    render(globals())
elif page == 'Code Explorer':
    from ui.pages.code_explorer import render
    render(active_repository)
elif page == 'Architecture':
    from ui.pages.architecture import render
    render(active_repository)
elif page == 'Code Review':
    from ui.pages.code_review import render
    render(active_repository)
elif page == 'Jobs':
    from ui.pages.background_jobs import render
    render()
