"""Streamlit client for the GitHub chat API."""

import os

from uuid import uuid4

import streamlit as st

st.set_page_config(page_title="GitHub Career Agent", page_icon=":material/code:")
API_URL = os.getenv("CAREER_AGENT_API_URL", "").rstrip("/")
state = st.session_state

# Browser requests keep FastAPI's HttpOnly cookie across page reloads.
chat_api = st.components.v2.component(
    "chat_api",
    js="""
    export default function ({data, setTriggerValue}) {
        const base = data.base || location.protocol + "//" + location.hostname + ":8000";
        const options = {method: data.method, credentials: "include", signal: AbortSignal.timeout(120000)};
        if (data.question) {
            options.headers = {"Content-Type": "application/json"};
            options.body = JSON.stringify({content: data.question});
        }
        fetch(base + data.path, options).then(async response => {
            const body = await response.json();
            setTriggerValue("result", {
                status: response.status, body, retry: response.headers.get("Retry-After")
            });
        }).catch(() => setTriggerValue("result", {status: 0}));
    }
    """,
)


def start_request(path, question=None):
    state.pending = dict(base=API_URL, path=path, method="GET" if path == "/chat_history" else "POST",
                         question=question, id=uuid4().hex)
    state.pop("error", None)


def finish_request():
    pending = state.pop("pending")
    result = state["api_" + pending["id"]]["result"]
    status = result["status"]
    if status == 200:
        if pending["question"]:
            state.messages.extend([{"role": "user", "content": pending["question"]}, result["body"]])
        else:
            state.messages = result["body"]
    elif status == 429 and result.get("retry"):
        state.error = f"Please wait {result['retry']} seconds before sending again."
    elif status == 422:
        state.error = "Enter a message between 1 and 2,000 characters."
    else:
        state.error = "Could not complete the request. Check the API and refresh history."


def show_message(message):
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.text(message["content"])
        else:
            st.markdown(message["content"])


if "messages" not in state:
    state.messages = []
    start_request("/chat_history")

busy = "pending" in state
with st.container(horizontal=True, vertical_alignment="center"):
    st.title("GitHub Career Agent", width="stretch")
    if st.button("New chat", icon=":material/add:", disabled=busy):
        start_request("/chat/new")
        st.rerun()
    if st.button("Refresh history", icon=":material/refresh:", disabled=busy):
        start_request("/chat_history")
        st.rerun()

if state.get("error"):
    st.error(state.error)

for message in state.messages:
    show_message(message)

welcome = st.empty()
question = st.chat_input("Ask about a GitHub profile or repository", max_chars=2000, disabled=busy)
if not state.messages and not question and not busy:
    with welcome.container():
        st.subheader("What would you like to explore?")
        st.caption("Share a public GitHub username or a repository like owner/repo.")
        
        

if question and question.strip():
    start_request("/chat", question.strip())
    st.rerun()

if busy:
    pending = state.pending
    if pending["question"]:
        show_message({"role": "user", "content": pending["question"]})
        st.caption("Preparing your reply?")
    else:
        st.caption("Loading chat?")
    chat_api(data=pending, key="api_" + pending["id"], on_result_change=finish_request)
