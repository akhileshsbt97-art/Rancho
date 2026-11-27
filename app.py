import html
import json
import os
import re

import streamlit as st
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

st.set_page_config(page_title="Rancho", page_icon="🤖", layout="wide",
                   initial_sidebar_state="expanded")

# ======================= Config =======================
DATA_DIR = "chat_data"
os.makedirs(DATA_DIR, exist_ok=True)

MODELS = ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]
DEFAULT_SETTINGS = {
    "bot_name": "Rancho",
    "model": MODELS[0],
    "temperature": 0.7,
    "instructions": "",
}

CARDS = [
    (":material/campaign:", "Write Social media post", "Write a catchy social media post about "),
    (":material/videocam:", "Create video script", "Create a short video script about "),
    (":material/newspaper:", "Write a press release", "Write a professional press release about "),
    (":material/health_and_safety:", "Health Tips", "Give me practical daily health tips for "),
    (":material/database:", "Design a database schema", "Design a database schema for "),
    (":material/code:", "Write frontend code", "Write clean frontend code (HTML, CSS, JS) for "),
]

# ======================= CSS =======================
CSS = """
<style>
footer {visibility: hidden;}
[data-testid="stAppDeployButton"] {display: none !important;}
[data-testid="stHeader"] {background: transparent !important;}



.stApp {background: #EEEEF8;}
.block-container {max-width: 900px; padding-top: 4rem;}
.stApp, .stApp p, .stApp span, .stApp label {color: #1E2250;}

/* ---------- Navy rail ---------- */
.st-key-rail {
    position: fixed; top: 0; left: 0; bottom: 0; width: 64px;
    background: #0F1B4D; z-index: 1000000;
    display: flex; flex-direction: column; align-items: center;
    padding: 18px 0; gap: 14px;
}
.st-key-rail > div {width: auto !important;}
.st-key-rail button {
    width: 42px; height: 42px; min-height: 42px; padding: 0;
    border-radius: 50%; border: none !important; background: transparent;
    display: flex; align-items: center; justify-content: center;
}
.st-key-rail button p {display: none;}
.st-key-rail button span {font-size: 24px; color: #FFFFFF !important; margin: 0;}
.st-key-rail button:hover {background: rgba(255,255,255,0.15);}
.st-key-rail_help {margin-top: auto;}

/* ---------- White sidebar ---------- */
[data-testid="stSidebar"][aria-expanded="true"] {
    width: 330px !important; min-width: 330px !important;
}
[data-testid="stSidebar"] {background: #FFFFFF !important; border-right: none !important;}
[data-testid="stSidebar"] > div:first-child {background: #FFFFFF !important;}
[data-testid="stSidebarContent"] {padding-left: 64px;}

/* Full width buttons */
[data-testid="stSidebar"] .stButton,
[class*="st-key-card_"], [class*="st-key-hopen_"], [class*="st-key-hdel_"],
[data-testid="stFormSubmitButton"] {width: 100% !important;}
[data-testid="stSidebar"] .stButton > button,
[class*="st-key-card_"] button, [class*="st-key-hopen_"] button,
[class*="st-key-hdel_"] button, [data-testid="stFormSubmitButton"] button {width: 100%;}

.st-key-new_chat button {
    background: #F6D96B !important; color: #1E2250 !important;
    border: none !important; border-radius: 30px !important; font-weight: 700;
}
.st-key-new_chat button:hover {background: #F1CE4A !important;}
.hist-title {font-weight: 700; margin: 18px 0 6px 2px; color: #1E2250;}

[class*="st-key-chat_"] button {
    background: transparent !important; border: none !important;
    box-shadow: none !important; justify-content: flex-start !important;
    padding: 8px 6px; color: #1E2250 !important; font-size: 0.85rem;
}
[class*="st-key-chat_"] button p {overflow: hidden; text-overflow: ellipsis; white-space: nowrap;}
[class*="st-key-chat_"] button:hover {background: #F1F1FA !important;}

[class*="st-key-sb_"] button {
    background: #F6F6FB; border: 1px solid #E6E6F2; border-radius: 10px;
    color: #1E2250; font-weight: 600;
}
[class*="st-key-sb_"] button:hover {background: #EEF0FF; border-color: #0F1B4D;}
.st-key-sb_logout button {border-color: #F1C0C0; color: #B42318;}

/* ---------- History page ---------- */
[class*="st-key-hopen_"] button {
    background: #FFFFFF; border: 1px solid #E6E6F2; border-radius: 12px;
    justify-content: flex-start; color: #1E2250;
}
[class*="st-key-hopen_"] button:hover {border-color: #0F1B4D;}
[class*="st-key-hdel_"] button {
    background: #FFFFFF; border: 1px solid #F1C0C0; border-radius: 12px; color: #B42318;
}

/* ---------- Cards ---------- */
[class*="st-key-card_"] button {
    height: 130px; background: #F6F6FB; border: 1px solid #E6E6F2;
    border-radius: 14px; box-shadow: none; color: #1E2250;
}
[class*="st-key-card_"] button:hover {background: #FFFFFF; border-color: #0F1B4D;}
[class*="st-key-card_"] button p {
    display: flex; flex-direction: column; align-items: center;
    gap: 14px; font-size: 0.85rem; margin: 0;
}
[class*="st-key-card_"] button p > span:first-child {font-size: 2.4rem;}

/* ---------- Forms ---------- */
[data-testid="stForm"] {background: #FFFFFF; border: 1px solid #E6E6F2; border-radius: 14px;}
[data-testid="stFormSubmitButton"] button {
    background: #0F1B4D; color: #FFFFFF; border: none; border-radius: 30px;
}
[data-testid="stFormSubmitButton"] button p {color: #FFFFFF !important;}

/* ---------- Chat messages ---------- */
[data-testid="stChatMessage"] {
    background: #FFFFFF; border-radius: 14px; padding: 12px 16px;
    border: 1px solid #E6E6F2; margin-bottom: 10px;
}

/* ---------- Message box ---------- */
[data-testid="stBottom"], [data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {background: transparent !important;}
[data-testid="stChatInput"] {
    background: #0F1B4D !important; border: none !important;
    border-radius: 40px !important; padding: 6px 8px;
}
[data-testid="stChatInput"] > div {background: transparent !important; border: none !important;}
[data-testid="stChatInput"] textarea {
    background: #FFFFFF !important; color: #1E2250 !important; border-radius: 30px !important;
}
[data-testid="stChatInput"] button {background: transparent !important;}
[data-testid="stChatInput"] button svg {fill: #FFFFFF !important; color: #FFFFFF !important;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ======================= Save / Load =======================
def user_file(user):
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", user.strip().lower())[:40] or "user"
    return os.path.join(DATA_DIR, f"{safe}.json")


def load_data(user):
    path = user_file(user)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"chats": {}, "settings": {}}


def save_data():
    data = {"chats": st.session_state.chats, "settings": st.session_state.settings}
    with open(user_file(st.session_state.user), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ======================= Login / Logout =======================
def login(name):
    name = name.strip()[:30]
    data = load_data(name)
    st.session_state.user = name
    st.session_state.chats = data.get("chats", {})
    st.session_state.settings = {**DEFAULT_SETTINGS, **data.get("settings", {})}
    st.session_state.current = None
    st.session_state.page = "chat"
    st.query_params["user"] = name


def logout():
    for k in ["user", "chats", "settings", "current", "page", "pending"]:
        st.session_state.pop(k, None)
    st.query_params.clear()


if "user" not in st.session_state:
    saved_user = st.query_params.get("user")
    if saved_user:
        login(saved_user)

if "user" not in st.session_state:
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.markdown("<h1 style='text-align:center'>🤖 Rancho</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center'>Apna naam likho aur shuru karo</p>",
                    unsafe_allow_html=True)
        with st.form("login_form"):
            name = st.text_input("Naam", placeholder="e.g. Rahul")
            ok = st.form_submit_button("Login")
        if ok:
            if name.strip():
                login(name)
                st.rerun()
            else:
                st.warning("Naam likhna zaroori hai.")
    st.stop()

st.session_state.setdefault("sidebar_open", True)


# ======================= Callbacks =======================
def goto(page):
    st.session_state.page = page


def toggle_sidebar():
    st.session_state.sidebar_open = not st.session_state.sidebar_open


def new_chat():
    st.session_state.current = None
    st.session_state.page = "chat"
    st.session_state.template = None


def open_chat(cid):
    st.session_state.current = cid
    st.session_state.page = "chat"


def delete_chat(cid):
    st.session_state.chats.pop(cid, None)
    if st.session_state.current == cid:
        st.session_state.current = None
    save_data()


def set_pending(prompt):
    st.session_state.pending = prompt


# ======================= Model =======================
@st.cache_resource
def get_model(name, temperature):
    return init_chat_model(f"groq:{name}", temperature=temperature)


def system_prompt():
    s = st.session_state.settings
    text = (
        f"Tumhara naam {s['bot_name']} hai. Tum ek friendly aur smart AI assistant ho. "
        f"Jab koi puche 'tum kaun ho', to batao ki tum {s['bot_name']} ho. "
        "User jis language me baat kare, usi me jawab do."
    )
    if s["instructions"].strip():
        text += " Extra instructions: " + s["instructions"].strip()
    return {"role": "system", "content": text}


# ======================= Left rail =======================
with st.container(key="rail"):
    st.button("Home", icon=":material/smart_toy:", key="rail_logo",
              help="New conversation", on_click=new_chat)
    st.button("Menu",
              icon=":material/menu_open:" if st.session_state.sidebar_open else ":material/menu:",
              key="rail_toggle", help="Sidebar show / hide", on_click=toggle_sidebar)
    st.button("Chat", icon=":material/forum:", key="rail_chat",
              help="Chat", on_click=goto, args=("chat",))
    st.button("Settings", icon=":material/settings:", key="rail_settings",
              help="Settings", on_click=goto, args=("settings",))
    st.button("History", icon=":material/history:", key="rail_history",
              help="All conversations", on_click=goto, args=("history",))
    st.button("Help", icon=":material/help:", key="rail_help",
              help="Help", on_click=goto, args=("help",))
    st.button("Logout", icon=":material/logout:", key="rail_logout",
              help="Logout", on_click=logout)

# Active icon yellow
active_key = {"chat": "rail_chat", "settings": "rail_settings",
              "history": "rail_history", "help": "rail_help"}[st.session_state.page]
st.markdown(
    f"<style>.st-key-{active_key} button {{background:#F6D96B !important;}}"
    f".st-key-{active_key} button span {{color:#0F1B4D !important;}}</style>",
    unsafe_allow_html=True,
)

# Sidebar show / hide (apne ☰ button se)
if st.session_state.sidebar_open:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"],
        [data-testid="stSidebar"][aria-expanded="false"],
        [data-testid="stSidebar"][aria-expanded="true"] {
            display: block !important;
            visibility: visible !important;
            transform: none !important;
            margin-left: 0 !important;
            width: 330px !important;
            min-width: 330px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {display: none !important;}
        [data-testid="stMain"], section.main {margin-left: 64px !important;}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ======================= Naya message =======================
if st.session_state.page == "chat":
    user_input = st.session_state.pop("pending", None)
    typed = st.chat_input("Send a message")
    user_input = user_input or typed

    if user_input:
        if st.session_state.current is None:
            cid = str(max([int(k) for k in st.session_state.chats] + [0]) + 1)
            st.session_state.chats[cid] = {"title": user_input[:30], "messages": []}
            st.session_state.current = cid
        st.session_state.chats[st.session_state.current]["messages"].append(
            {"role": "user", "content": user_input}
        )
        save_data()


# ======================= Sidebar =======================
def sec(icon, title):
    st.markdown(
        f'<div style="font-weight:700;margin:22px 0 8px 2px;padding-top:14px;'
        f'border-top:1px solid #E6E6F2;color:#1E2250">{icon} {title}</div>',
        unsafe_allow_html=True,
    )


with st.sidebar:
    s = st.session_state.settings
    chats = st.session_state.chats

    # ---- Chat ----
    st.button("New Conversation", icon=":material/add:", key="new_chat", on_click=new_chat)
    st.markdown('<div class="hist-title">💬 Conversation History</div>', unsafe_allow_html=True)

    if not chats:
        st.caption("Abhi koi chat nahi hai.")
    else:
        with st.container(height=260, border=False):
            for cid in reversed(list(chats)):
                st.button(chats[cid]["title"], icon=":material/chat_bubble:",
                          key=f"chat_{cid}", on_click=open_chat, args=(cid,))

    cur_id = st.session_state.current
    if cur_id and st.session_state.page == "chat":
        st.markdown(
            f"<style>.st-key-chat_{cur_id} button {{background:#EEF0FF !important; font-weight:600;}}</style>",
            unsafe_allow_html=True,
        )

    # ---- Settings ----
    sec("⚙️", "Settings")
    st.caption(f"Bot: **{s['bot_name']}**")
    st.caption(f"Model: **{s['model']}**")
    st.caption(f"Temperature: **{s['temperature']}**")
    if s["instructions"].strip():
        st.caption(f"Instructions: {s['instructions'][:60]}")
    st.button("Edit settings", icon=":material/settings:", key="sb_edit_settings",
              on_click=goto, args=("settings",))

    # ---- History ----
    sec("🕘", "History")
    total_msgs = sum(len(c["messages"]) for c in chats.values())
    st.caption(f"Total chats: **{len(chats)}**")
    st.caption(f"Total messages: **{total_msgs}**")
    st.button("All conversations", icon=":material/history:", key="sb_all_history",
              on_click=goto, args=("history",))

    # ---- Help ----
    sec("❓", "Help")
    st.caption("• Card par click karke jaldi shuru karo")
    st.caption("• Left rail ke ☰ se sidebar chhupao ya dikhao")
    st.caption("• Settings me bot ka naam aur model badlo")
    st.button("Open help", icon=":material/help:", key="sb_help",
              on_click=goto, args=("help",))

    # ---- Account ----
    sec("👤", "Account")
    st.caption(f"Logged in: **{st.session_state.user}**")
    st.button("Logout", icon=":material/logout:", key="sb_logout", on_click=logout)


# ======================= Pages =======================
def brand():
    name = html.escape(st.session_state.settings["bot_name"])
    st.markdown(
        f"""
        <div style="
            width:100%;
            text-align:center;
            font-size:5.5rem;
            font-weight:900;
            letter-spacing:3px;
            line-height:1.1;
            color:#0F1B4D;
            margin:0 0 6px 0;
            padding:0;
        ">{name}</div>
        <div style="
            width:100%;
            text-align:center;
            font-size:1.2rem;
            color:#4A5280;
            margin:0 0 22px 0;
        ">Kuchh bhi poochho, Mai jawab dunga</div>
        """,
        unsafe_allow_html=True,
    )


def page_chat():
    brand()

    cur = st.session_state.current
    messages = st.session_state.chats[cur]["messages"] if cur else []

    if not messages:
        st.markdown(
            f"<p style='text-align:center;font-size:1.3rem;margin-bottom:28px'>"
            f"Namaste, {html.escape(st.session_state.user)}! 👋</p>",
            unsafe_allow_html=True,
        )
        for row in range(2):
            cols = st.columns(3)
            for col in range(3):
                i = row * 3 + col
                icon, label, prompt = CARDS[i]
                with cols[col]:
                    st.button(f"{icon}\n\n{label}", key=f"card_{i}",
                              on_click=set_pending, args=(prompt,))
        return

    for m in messages:
        with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🤖"):
            st.markdown(m["content"])

    if messages[-1]["role"] == "user":
        s = st.session_state.settings
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Soch raha hu..."):
                try:
                    model = get_model(s["model"], s["temperature"])
                    reply = model.invoke([system_prompt()] + messages).content
                except Exception as e:
                    reply = f"⚠️ Error aaya: {e}"
            st.markdown(reply)
        messages.append({"role": "assistant", "content": reply})
        save_data()


def page_chat():
    brand()
    cur = st.session_state.current
    messages = st.session_state.chats[cur]["messages"] if cur else []

    if not messages:
        st.markdown(
            f"<h2 style='text-align:center;margin-bottom:24px'>"
            f"Namaste, {html.escape(st.session_state.user)}! 👋</h2>",
            unsafe_allow_html=True,
        )
        for row in range(2):
            cols = st.columns(3)
            for col in range(3):
                i = row * 3 + col
                icon, label, prompt = CARDS[i]
                with cols[col]:
                    st.button(f"{icon}\n\n{label}", key=f"card_{i}",
                              on_click=set_pending, args=(prompt,))
        return

    for m in messages:
        with st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🤖"):
            st.markdown(m["content"])

    if messages[-1]["role"] == "user":
        s = st.session_state.settings
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Soch raha hu..."):
                try:
                    model = get_model(s["model"], s["temperature"])
                    reply = model.invoke([system_prompt()] + messages).content
                except Exception as e:
                    reply = f"⚠️ Error aaya: {e}"
            st.markdown(reply)
        messages.append({"role": "assistant", "content": reply})
        save_data()


def page_settings():
    st.subheader("⚙️ Settings")
    s = st.session_state.settings

    with st.form("settings_form"):
        bot_name = st.text_input("Bot ka naam", value=s["bot_name"])
        model = st.selectbox("Model", MODELS,
                             index=MODELS.index(s["model"]) if s["model"] in MODELS else 0)
        temperature = st.slider("Temperature (0 = seedha, 1 = creative)", 0.0, 1.0,
                                float(s["temperature"]), 0.1)
        instructions = st.text_area("Extra instructions (optional)", value=s["instructions"],
                                    placeholder="e.g. Hamesha chhote jawab do")
        if st.form_submit_button("Save settings"):
            st.session_state.settings = {
                "bot_name": bot_name.strip() or "Rancho",
                "model": model,
                "temperature": temperature,
                "instructions": instructions,
            }
            save_data()
            st.success("Settings save ho gayi!")

    st.markdown("#### Data")
    st.download_button(
        "Download my chats (JSON)",
        data=json.dumps(st.session_state.chats, ensure_ascii=False, indent=2),
        file_name=f"{st.session_state.user}_chats.json",
        mime="application/json",
    )

    st.markdown("#### Danger zone")
    confirm = st.checkbox("Haan, meri saari history delete karo")
    if st.button("Delete all chats", disabled=not confirm):
        st.session_state.chats = {}
        st.session_state.current = None
        save_data()
        st.rerun()


def page_history():
    st.subheader("🕘 All Conversations")
    chats = st.session_state.chats
    if not chats:
        st.info("Abhi koi conversation nahi hai.")
        return
    for cid in reversed(list(chats)):
        c = chats[cid]
        col1, col2 = st.columns([8, 2])
        with col1:
            st.button(f"{c['title']}  ·  {len(c['messages'])} messages",
                      icon=":material/chat_bubble:", key=f"hopen_{cid}",
                      on_click=open_chat, args=(cid,))
        with col2:
            st.button("Delete", icon=":material/delete:", key=f"hdel_{cid}",
                      on_click=delete_chat, args=(cid,))


def page_help():
    st.subheader("❓ Help")
    st.markdown(
        """
- **Nayi conversation:** rail ka 🤖 icon ya sidebar ka *New Conversation*
- **Sidebar show/hide:** rail ka ☰ icon
- **Purani chat kholo:** sidebar me chat par click karo
- **Settings:** bot ka naam, model, temperature, extra instructions badlo
- **History:** saari conversations ek jagah, wahan se delete bhi kar sakte ho
- **Logout:** dubara usi naam se login karoge to history wapas milegi
        """
    )


PAGES = {"chat": page_chat, "settings": page_settings,
         "history": page_history, "help": page_help}
PAGES[st.session_state.page]()