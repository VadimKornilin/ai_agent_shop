from pathlib import Path

import streamlit as st

from app.agent import Agent
from app.shop import connect

st.set_page_config(page_title="Поддержка курсов")
st.title("Поддержка онлайн-курсов")
st.caption("Для вопросов о заказе укажите email. Для оформления добавьте номер заказа.")
Path("data").mkdir(exist_ok=True)
if "agent" not in st.session_state:
    st.session_state.agent = Agent(connect("data/shop.db"), log="artifacts/chat.jsonl")
agent = st.session_state.agent
if st.button("Новый диалог"):
    agent.db.close()
    del st.session_state.agent
    st.rerun()
for message in agent.history:
    st.chat_message(message["role"]).text(message["content"])
if agent.pending:
    yes, no = st.columns(2)
    if yes.button("Подтвердить", type="primary"):
        agent.decide(True)
        st.rerun()
    if no.button("Отменить"):
        agent.decide(False)
        st.rerun()
elif question := st.chat_input("Ваш вопрос", max_chars=2000):
    st.chat_message("user").text(question)
    with st.spinner("Проверяю…"):
        agent.turn(question)
    st.rerun()
