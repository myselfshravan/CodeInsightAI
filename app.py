import time
import datetime

import streamlit as st
from interface import OpenAIChatAgent
from api import make_respond_api

st.set_page_config(page_title='CodeInsightAI | Ask the code', page_icon='🧑‍💻')

# Any OpenAI-compatible endpoint works (OpenAI, Groq, Together, Ollama, vLLM, ...).
# Defaults to OpenAI; set LLM_BASE_URL + LLM_MODEL in secrets to point at a code model.
selected_model = st.secrets.get("LLM_MODEL", "gpt-4o-mini")
if "api" not in st.session_state: st.session_state.api = make_respond_api(st.secrets, respond_col="respond")
api = st.session_state.api
if "agent" not in st.session_state:
    st.session_state.agent = OpenAIChatAgent(
        selected_model,
        base_url=st.secrets.get("LLM_BASE_URL", OpenAIChatAgent.OPENAI_URI),
        backup_model=st.secrets.get("LLM_BACKUP_MODEL", "gpt-4o-mini"),
    )
    st.session_state.agent.OPENAI_API_KEY = st.secrets.get("OPENAI_API_KEY", "")
    st.session_state.agent.ANYSCALE_API_KEY = st.secrets.get("LLM_API_KEY", st.secrets.get("OPENAI_API_KEY", ""))
if "respond_id" not in st.session_state: st.session_state.respond_id = None
if "code_input" not in st.session_state: st.session_state.code_input = ""
if "query_text" not in st.session_state: st.session_state.query_text = ""
if 'result' not in st.session_state: st.session_state.result = ""


def reset_session():
    st.session_state.clear()
    st.session_state.api = api


def load_respond(respond):
    st.session_state.respond_id = respond.id
    st.session_state.code_input = respond.get("code_input")
    st.session_state.query_text = respond.get("query_text")
    st.session_state.result = respond.get("respond_text")


def delete_respond(respond):
    if respond.id == st.session_state.respond_id: reset_session()
    respond.reference.delete()


def message_stream(text: str):
    for ch in text:
        yield ch
        time.sleep(0.005)


def prompt_template(code, query):
    return f"""
    Here is the code below
    ---
    {code}
    ---
    \n\n
    Here is the query
    "{query}"
    """


with st.sidebar:
    st.markdown("<h1 style='color:white;'> Welcome!</h1>", unsafe_allow_html=True)
    st.divider()
    c1, _ = st.columns([4, 1])
    c1.button(
        "New Respond",
        on_click=reset_session,
        type="primary" if st.session_state.respond_id is None else "secondary",
        use_container_width=True,
    )

    responds = list(api.get_responds())
    sorted_responds = sorted(responds, key=lambda x: x.get("timestamp"), reverse=True)

    for _respond in sorted_responds:
        c1, c2 = st.columns([4, 1])
        timestamp = datetime.datetime.fromtimestamp(_respond.get("timestamp"))
        formated_timestamp = timestamp.strftime("%H:%M | %d %b")
        c1.button(
            _respond.id,
            on_click=lambda respond=_respond: load_respond(respond),
            type="primary" if _respond.id == st.session_state.respond_id else "secondary",
            use_container_width=True,
            help=formated_timestamp,
        )
        c2.button("🗑", on_click=lambda respond=_respond: delete_respond(respond), key=_respond.id)


st.markdown('<style>' + open('styles.css').read() + '</style>', unsafe_allow_html=True)

st.title('Code Insight AI')
st.subheader('Ask the code and get the explanation.')
st.divider()

if st.session_state.result:
    with st.expander('Code', expanded=True):
        st.code(st.session_state.code_input)
    # st.caption('The above code was used to generate the response.')
    st.divider()
    st.write('User Query:')
    st.info(st.session_state.query_text)
    st.write('AI Response:')
    st.write(st.session_state.result)


else:
    input_type = st.radio('Choose the input method:', ['Type', 'Upload'], index=0, horizontal=True)
    if input_type == 'Upload':
        uploaded_file = st.file_uploader('Upload the code', type=['py', 'js', 'jsx'], accept_multiple_files=False)
        if uploaded_file:
            code_ = uploaded_file.read().decode()
            st.code(code_)
            st.session_state.code_input = code_

    elif input_type == 'Type':
        st.session_state.code_input = st.text_area('Enter your code here:', placeholder='Please the code.', height=300,
                                                   value=st.session_state.code_input)

    query_text = st.text_input('Enter your question:', placeholder='How does the above code works?',
                               disabled=not st.session_state.code_input)

    if st.button('Ask', key='ask_button'):
        with st.session_state.agent(use_backup=False) as agent:
            with st.spinner('Thinking...'):
                prompt = prompt_template(st.session_state.code_input, query_text)
                response = agent.respond(prompt)
                st.session_state.respond_id = st.session_state.api.log(st.session_state.code_input, response,
                                                                       query_text, "Ask the Code App")
            st.write_stream(message_stream(response))
            st.session_state.result = response
            st.session_state.query_text = query_text
            st.rerun()
