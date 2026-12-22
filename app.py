"""Aura AI: single-file Streamlit chatbot. Run with `streamlit run app.py`."""
import re
import time
import uuid

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Aura AI", page_icon="✨", layout="wide", initial_sidebar_state="expanded")

try:
    from main import ask_question  # existing OpenAI integration, unchanged
except Exception as exc:
    st.error(f"Aura AI couldn't start: {exc} Add OPENAI_API_KEY to your .env file and restart the app.")
    st.stop()

# ======================= THEME =======================
FONT_IMPORT = "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');"

LIGHT = {
    "bg": "#FFFFFF", "sidebar": "#F6F3FF", "surface": "#FFFFFF",
    "lav": "#EFEAFE", "lav2": "#E2D9FC", "border": "#E6E0F7",
    "text": "#1F1B3A", "muted": "#6F6A8E",
    "accent": "#7C3AED", "accent2": "#6D28D9", "accent-soft": "#F3EEFF",
    "shadow": "0 1px 2px rgba(76,29,149,.06), 0 10px 28px rgba(76,29,149,.08)",
}
DARK = {
    "bg": "#14121F", "sidebar": "#1A1729", "surface": "#1E1B2E",
    "lav": "#2A2545", "lav2": "#3A3260", "border": "#2F2A48",
    "text": "#ECE9FA", "muted": "#A39EC4",
    "accent": "#8B5CF6", "accent2": "#B79CFF", "accent-soft": "#272243",
    "shadow": "0 1px 2px rgba(0,0,0,.3), 0 10px 28px rgba(0,0,0,.35)",
}

BASE_CSS = """
html, body, .stApp, button, input, textarea { font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif; }
.stApp { background: var(--bg); color: var(--text); }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li,
.stApp label, [data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted); }
hr { border-color: var(--border) !important; }

/* chrome */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stMainMenu"],
[data-testid="stAppDeployButton"], footer, #MainMenu { display: none !important; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 860px; padding: 2rem 1.5rem 7rem; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-thumb { background: var(--lav2); border-radius: 8px; }

/* buttons */
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"] {
  border-radius: 12px; font-weight: 500; transition: background .15s, border-color .15s, box-shadow .15s;
}
[data-testid="stBaseButton-secondary"] {
  background: var(--surface); color: var(--text); border: 1px solid var(--border);
}
[data-testid="stBaseButton-secondary"]:hover { background: var(--accent-soft); border-color: var(--accent); color: var(--accent2); }
[data-testid="stBaseButton-secondary"] p { color: inherit; }
[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #8B5CF6, #6D28D9); color: #fff; border: none;
  box-shadow: 0 6px 16px rgba(109,40,217,.25);
}
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.07); color: #fff; }
[data-testid="stBaseButton-primary"] p { color: #fff; }

/* inputs */
[data-baseweb="input"], [data-baseweb="base-input"] { background: var(--surface) !important; border-color: var(--border) !important; border-radius: 12px !important; }
input { color: var(--text) !important; }
[data-testid="stPopoverBody"], div[role="dialog"] { background: var(--surface) !important; color: var(--text); border: 1px solid var(--border); border-radius: 16px; }
[data-testid="stPopoverBody"] { min-width: 230px; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--border); border-radius: 16px; background: var(--surface); }

/* sidebar */
[data-testid="stSidebar"] { background: var(--sidebar); border-right: 1px solid var(--border); }
[data-testid="stSidebarUserContent"] { padding: 1rem .6rem; }
.brand { display: flex; align-items: center; gap: .7rem; padding: .2rem .3rem 1rem; }
.brand-mark, .hero-avatar, .profile-avatar {
  display: grid; place-items: center; color: #fff;
  background: linear-gradient(135deg, #A78BFA, #6D28D9);
}
.brand-mark { width: 38px; height: 38px; border-radius: 12px; font-size: 1.15rem; box-shadow: 0 6px 14px rgba(109,40,217,.3); }
.brand-name { font-weight: 700; font-size: 1.1rem; color: var(--text); line-height: 1.2; }
.brand-sub { font-size: .75rem; color: var(--muted); }
.side-label { font-size: .78rem; font-weight: 600; color: var(--muted); padding: .9rem .4rem .2rem; }
.st-key-newchat button { height: 2.75rem; margin-bottom: .2rem; }
.st-key-search input {
  padding-left: 2.2rem; background-repeat: no-repeat; background-position: .75rem center;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%238B7FB8' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E");
}
[class*="st-key-chat_"] button, [class*="st-key-active_"] button {
  background: transparent; border: none; box-shadow: none; justify-content: flex-start; text-align: left; padding: .5rem .7rem;
}
[class*="st-key-chat_"] button:hover { background: var(--lav); color: var(--text); }
[class*="st-key-active_"] button, [class*="st-key-active_"] button:hover { background: var(--lav); color: var(--accent2); font-weight: 600; }
[class*="st-key-chat_"] button p, [class*="st-key-active_"] button p { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
[data-testid="stSidebar"] [data-testid="stPopover"] > button { background: transparent; border: none; padding: .35rem 0; color: var(--muted); }
[data-testid="stSidebar"] [data-testid="stPopover"] > button:hover { background: var(--lav); }
.st-key-clearall button, .st-key-settings_btn button { justify-content: flex-start; background: transparent; border-color: transparent; color: var(--muted); }
.profile { display: flex; align-items: center; gap: .7rem; margin-top: .5rem; padding: .7rem; border: 1px solid var(--border); border-radius: 14px; background: var(--surface); }
.profile-avatar { width: 34px; height: 34px; border-radius: 50%; font-weight: 600; font-size: .9rem; }
.profile-name { font-weight: 600; font-size: .88rem; color: var(--text); line-height: 1.2; }
.profile-sub { font-size: .74rem; color: var(--muted); }

/* welcome */
.hero { text-align: center; padding: 2.5rem 0 1.5rem; }
.hero-avatar { width: 76px; height: 76px; border-radius: 24px; font-size: 2rem; margin: 0 auto 1.4rem; box-shadow: 0 14px 34px rgba(109,40,217,.32); }
.hero h1 { font-size: 2.1rem; font-weight: 700; letter-spacing: -.02em; margin: 0 0 .4rem; padding: 0; }
.hero p { color: var(--muted) !important; font-size: 1.05rem; margin: 0 0 2.2rem; }
.hero h3 { font-size: 1.05rem; font-weight: 600; margin: 0; }
[class*="st-key-sug_"] button {
  height: auto; min-height: 96px; padding: 1rem 1.15rem; border-radius: 16px;
  justify-content: flex-start; align-items: flex-start; text-align: left; box-shadow: var(--shadow);
}
[class*="st-key-sug_"] button [data-testid="stMarkdownContainer"] { text-align: left; }
[class*="st-key-sug_"] button p { margin: 0; font-size: .98rem; }
[class*="st-key-sug_"] button p + p { color: var(--muted); font-size: .84rem; font-weight: 400; margin-top: .3rem; }

/* conversation */
.topbar-title { font-weight: 600; font-size: .95rem; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.st-key-clear_current button { font-size: .82rem; padding: .25rem .5rem; }
[data-testid="stChatMessage"] { background: transparent; padding: .6rem 0; gap: .85rem; align-items: flex-start; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { flex-direction: row-reverse; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
  background: var(--lav); border-radius: 18px 18px 4px 18px; padding: .7rem 1rem; max-width: 82%; width: fit-content;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"] {
  background: var(--surface); border: 1px solid var(--border); border-radius: 18px 18px 18px 4px;
  padding: .85rem 1.15rem; box-shadow: var(--shadow); max-width: 100%;
}
[data-testid="stChatMessageAvatarAssistant"] { background: linear-gradient(135deg, #8B5CF6, #6D28D9); color: #fff; border-radius: 12px; }
[data-testid="stChatMessageAvatarUser"] { background: var(--lav2); color: var(--accent2); border-radius: 12px; }
[data-testid="stChatMessageContent"] p, [data-testid="stChatMessageContent"] li { line-height: 1.65; }

/* code: light card in both themes so token colours stay readable */
.stMarkdown pre, [data-testid="stCode"] pre { background: #F3F0FF !important; color: #2D2A45; border-radius: 14px; }
[data-testid="stCode"], .stMarkdown pre { border: 1px solid #E2D9FC; border-radius: 14px !important; }
.stMarkdown :not(pre) > code { background: var(--accent-soft); color: var(--accent2); border-radius: 6px; padding: .1em .4em; }

/* typing indicator */
.typing { display: inline-flex; gap: 5px; padding: .45rem 0; }
.typing span { width: 7px; height: 7px; border-radius: 50%; background: var(--accent); opacity: .3; animation: aura-blink 1.2s infinite ease-in-out; }
.typing span:nth-child(2) { animation-delay: .18s; }
.typing span:nth-child(3) { animation-delay: .36s; }
@keyframes aura-blink { 0%, 80%, 100% { opacity: .25; transform: translateY(0); } 40% { opacity: 1; transform: translateY(-3px); } }
@media (prefers-reduced-motion: reduce) { .typing span { animation: none; opacity: .6; } }

/* chat input */
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] { background: var(--bg); }
[data-testid="stChatInput"] {
  border-radius: 28px; border: 1px solid var(--border); background: var(--surface); box-shadow: var(--shadow);
  transition: border-color .15s, box-shadow .15s;
}
[data-testid="stChatInput"] > div { background: transparent; border: none; }
[data-testid="stChatInput"]:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(124,58,237,.16); }
[data-testid="stChatInput"] textarea { color: var(--text) !important; background: transparent !important; padding: .9rem 1rem; }
[data-testid="stChatInputSubmitButton"] { background: var(--accent) !important; color: #fff !important; border-radius: 50%; }
[data-testid="stChatInputSubmitButton"]:disabled { background: var(--lav2) !important; color: var(--muted) !important; }

@media (max-width: 768px) {
  [data-testid="stMainBlockContainer"], .block-container { padding: 1.5rem 1rem 7rem; }
  .hero h1 { font-size: 1.55rem; }
  [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] { max-width: 92%; }
}
"""


def build_css(dark: bool = False) -> str:
    tokens = DARK if dark else LIGHT
    root = ":root{" + ";".join(f"--{k}:{v}" for k, v in tokens.items()) + "}"
    return f"<style>{FONT_IMPORT}{root}{BASE_CSS}</style>"


# ======================= CHAT STATE =======================
DEFAULT_TITLE = "New chat"
HISTORY_TURNS = 10  # past user/assistant exchanges sent as context
SYSTEM_PREAMBLE = (
    "You are Aura AI, a friendly and knowledgeable assistant. "
    "Answer clearly in Markdown. Put code in fenced code blocks with a language tag."
)


def init_state():
    ss = st.session_state
    ss.setdefault("chats", {})            # chat_id -> chat dict
    ss.setdefault("active_chat_id", None)
    ss.setdefault("view", "chat")         # "chat" | "settings"
    ss.setdefault("dark", False)
    ss.setdefault("pending_prompt", None)


# ---------- selection / creation ----------
def get_active_chat():
    return st.session_state.chats.get(st.session_state.active_chat_id)


def new_chat():
    """Go back to the welcome screen; the chat is created on the first message."""
    st.session_state.active_chat_id = None
    st.session_state.view = "chat"


def select_chat(chat_id):
    st.session_state.active_chat_id = chat_id
    st.session_state.view = "chat"


def _create_chat():
    chat_id = uuid.uuid4().hex[:10]
    now = time.time()
    st.session_state.chats[chat_id] = {
        "id": chat_id, "title": DEFAULT_TITLE, "messages": [],
        "created": now, "updated": now,
    }
    st.session_state.active_chat_id = chat_id
    st.session_state.view = "chat"
    return st.session_state.chats[chat_id]


def generate_title(text, limit=40):
    clean = " ".join(text.split())
    return clean if len(clean) <= limit else clean[: limit - 1].rstrip() + "…"


def add_message(role, content):
    chat = get_active_chat() or _create_chat()
    if role == "user" and not chat["messages"]:
        chat["title"] = generate_title(content)
    chat["messages"].append({"role": role, "content": content})
    chat["updated"] = time.time()
    return chat


# ---------- management ----------
def rename_chat(chat_id, title):
    title = " ".join((title or "").split())
    if title and chat_id in st.session_state.chats:
        st.session_state.chats[chat_id]["title"] = title[:60]


def delete_chat(chat_id):
    st.session_state.chats.pop(chat_id, None)
    if st.session_state.active_chat_id == chat_id:
        st.session_state.active_chat_id = None


def clear_current_chat():
    chat = get_active_chat()
    if chat:
        chat["messages"] = []
        chat["title"] = DEFAULT_TITLE


def clear_all_chats():
    st.session_state.chats = {}
    st.session_state.active_chat_id = None


def search_chats(query):
    """Match on title or message content, newest first."""
    q = (query or "").strip().lower()
    chats = sorted(st.session_state.chats.values(), key=lambda c: c["updated"], reverse=True)
    if not q:
        return chats
    return [
        c for c in chats
        if q in c["title"].lower() or any(q in m["content"].lower() for m in c["messages"])
    ]


# ---------- views / settings ----------
def open_settings():
    st.session_state.view = "settings"


def close_settings():
    st.session_state.view = "chat"


def set_dark_from_toggle():
    st.session_state.dark = st.session_state.dark_toggle


def queue_prompt(text):
    st.session_state.pending_prompt = text
    st.session_state.view = "chat"


# ---------- prompt building ----------
def build_prompt(messages):
    """Fold this chat's history into a single string for ask_question(question)."""
    latest = messages[-1]["content"]
    history = messages[:-1][-HISTORY_TURNS * 2:]
    parts = [SYSTEM_PREAMBLE]
    if history:
        lines = [f"{'User' if m['role'] == 'user' else 'Assistant'}: {m['content']}" for m in history]
        parts.append("Conversation so far:\n" + "\n\n".join(lines))
    parts.append(f"User: {latest}\n\nReply as Assistant to the latest user message.")
    return "\n\n".join(parts)


# ======================= UI COMPONENTS =======================
SUGGESTIONS = [
    ("💻", "Coding Assistant", "Write, debug and explain code",
     "Write a Python function that reads a CSV file and prints a summary of each column. Add clear comments and an example of how to use it."),
    ("📚", "Learn Something New", "Understand any topic simply",
     "Explain how large language models work in simple terms using an everyday analogy, then suggest three things I can learn next."),
    ("✍️", "Writing Assistant", "Draft, edit and polish text",
     "Help me write a short, friendly email to my team announcing a new project kickoff next Monday."),
    ("💡", "Creative Ideas", "Brainstorm projects and names",
     "Give me five creative side-project ideas I could finish in a weekend, with a one-line plan for each."),
]

TYPING_HTML = (
    '<div class="typing" role="status" aria-label="Aura AI is typing">'
    "<span></span><span></span><span></span></div>"
)


def _label(text, limit=30):
    """Shorten a title and escape Markdown so button labels render literally."""
    text = text if len(text) <= limit else text[: limit - 1].rstrip() + "…"
    return re.sub(r"([\\`*_{}\[\]()#+\-.!~|<>$])", r"\\\1", text)


# ---------- dialogs ----------
@st.dialog("Clear all chats?")
def confirm_clear_all():
    count = len(st.session_state.chats)
    st.write(f"This permanently deletes {count} conversation{'s' if count != 1 else ''}. You can't undo this.")
    left, right = st.columns(2)
    if left.button("Cancel", use_container_width=True):
        st.rerun()
    if right.button("Delete all", type="primary", use_container_width=True):
        clear_all_chats()
        st.rerun()


# ---------- sidebar ----------
def _chat_row(chat):
    cid = chat["id"]
    active = cid == st.session_state.active_chat_id and st.session_state.view == "chat"
    title_col, menu_col = st.columns([5, 1], vertical_alignment="center", gap="small")
    title_col.button(
        _label(chat["title"]), key=f"{'active' if active else 'chat'}_{cid}",
        on_click=select_chat, args=(cid,), use_container_width=True,
    )
    with menu_col.popover(":material/more_horiz:", use_container_width=True):
        st.text_input("Rename chat", value=chat["title"], key=f"rn_{cid}", label_visibility="collapsed")
        st.button("Save name", key=f"rnb_{cid}", icon=":material/edit:", use_container_width=True,
                  on_click=lambda c=cid: rename_chat(c, st.session_state.get(f"rn_{c}")))
        st.button("Delete chat", key=f"del_{cid}", icon=":material/delete:", use_container_width=True,
                  on_click=delete_chat, args=(cid,))


def render_sidebar():
    with st.sidebar:
        st.markdown(
            '<div class="brand"><div class="brand-mark">✦</div><div>'
            '<div class="brand-name">Aura AI</div>'
            '<div class="brand-sub">Powered by GPT-5 Mini</div></div></div>',
            unsafe_allow_html=True,
        )
        st.button("New chat", icon=":material/add:", key="newchat", type="primary",
                  use_container_width=True, on_click=new_chat)
        query = st.text_input("Search chats", placeholder="Search chats", key="search",
                              label_visibility="collapsed")
        st.markdown('<div class="side-label">Chat history</div>', unsafe_allow_html=True)

        chats = search_chats(query)
        with st.container(height=330, border=False):
            if not chats:
                st.caption("No matching chats." if query else "Your conversations will appear here.")
            for chat in chats:
                _chat_row(chat)

        if st.session_state.chats and st.button(
            "Clear all chats", icon=":material/delete_sweep:", key="clearall", use_container_width=True
        ):
            confirm_clear_all()

        st.divider()
        st.button("Settings", icon=":material/settings:", key="settings_btn",
                  use_container_width=True, on_click=open_settings)
        st.markdown(
            '<div class="profile"><div class="profile-avatar">G</div><div>'
            '<div class="profile-name">Guest User</div>'
            '<div class="profile-sub">Personal workspace</div></div></div>',
            unsafe_allow_html=True,
        )


# ---------- main area ----------
def render_welcome():
    st.markdown(
        '<div class="hero"><div class="hero-avatar">✦</div>'
        "<h1>Hello, Welcome to Aura AI!</h1>"
        "<p>Your intelligent AI assistant is ready to help.</p>"
        "<h3>How can I help you today?</h3></div>",
        unsafe_allow_html=True,
    )
    for row in (SUGGESTIONS[:2], SUGGESTIONS[2:]):
        cols = st.columns(2, gap="medium")
        for col, (icon, title, desc, prompt) in zip(cols, row):
            slug = title.split()[0].lower()
            col.button(f"{icon} **{title}**\n\n{desc}", key=f"sug_{slug}",
                       use_container_width=True, on_click=queue_prompt, args=(prompt,))


def render_topbar(chat):
    left, right = st.columns([5, 1], vertical_alignment="center")
    left.markdown(f'<div class="topbar-title">{_escape_html(chat["title"])}</div>', unsafe_allow_html=True)
    if chat["messages"]:
        right.button("Clear chat", icon=":material/mop:", key="clear_current",
                     use_container_width=True, on_click=clear_current_chat)


def _escape_html(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render_messages(chat):
    for msg in chat["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def generate_reply(chat, ask_fn):
    """Show a typing indicator, call the model, then swap in the answer."""
    with st.chat_message("assistant"):
        slot = st.empty()
        slot.markdown(TYPING_HTML, unsafe_allow_html=True)
        try:
            answer = ask_fn(build_prompt(chat["messages"]))
        except Exception:
            slot.error("Aura AI couldn't get a response. Check your connection and API key, then send your message again.")
            return
        slot.markdown(answer)
    add_message("assistant", answer)


def scroll_to_latest():
    html = ("<script>const d=window.parent.document;"
            "const m=d.querySelector('[data-testid=\"stMain\"]')||d.querySelector('section.main');"
            "if(m){m.scrollTo({top:m.scrollHeight,behavior:'smooth'});}</script>")
    try:
        if hasattr(st, "iframe"):          # newer Streamlit
            st.iframe(html, height=1)
        else:                              # older Streamlit
            components.html(html, height=0)
    except Exception:
        pass  # Streamlit still auto-scrolls on new messages


# ---------- settings ----------
def render_settings():
    st.button("Back to chat", icon=":material/arrow_back:", key="back", on_click=close_settings)
    st.markdown("## Settings")

    with st.container(border=True):
        st.markdown("**AI model**")
        st.markdown("GPT-5 Mini  \n`gpt-5-mini`, provided by OpenAI")
        st.caption("Your API key is read from the server's .env file and is never sent to the browser.")

    with st.container(border=True):
        st.markdown("**Appearance**")
        st.toggle("Dark mode", value=st.session_state.dark, key="dark_toggle",
                  on_change=set_dark_from_toggle)

    with st.container(border=True):
        st.markdown("**Conversation history**")
        count = len(st.session_state.chats)
        st.caption(f"{count} saved conversation{'s' if count != 1 else ''} in this session.")
        if st.button("Clear conversation history", icon=":material/delete_sweep:",
                     key="settings_clear", disabled=count == 0):
            confirm_clear_all()

    with st.container(border=True):
        st.markdown("**About Aura AI**")
        st.caption("Aura AI is an AI chat assistant built with Streamlit and the OpenAI API. "
                   "Conversations are kept in your current browser session and are cleared when you close or refresh the tab. "
                   "Version 1.0.")


# ======================= APP =======================
init_state()
st.markdown(build_css(st.session_state.dark), unsafe_allow_html=True)

in_chat = st.session_state.view == "chat"

# Read input first so the sidebar reflects the new chat/title on this same run.
prompt = None
if in_chat:
    prompt = st.chat_input("Message Aura AI...") or st.session_state.pop("pending_prompt", None)
awaiting_reply = False
if prompt and prompt.strip():
    add_message("user", prompt.strip())
    awaiting_reply = True

render_sidebar()

if not in_chat:
    render_settings()
else:
    chat = get_active_chat()
    if not chat or not chat["messages"]:
        if chat:
            render_topbar(chat)
        render_welcome()
    else:
        render_topbar(chat)
        render_messages(chat)
        if awaiting_reply:
            generate_reply(chat, ask_question)
        scroll_to_latest()