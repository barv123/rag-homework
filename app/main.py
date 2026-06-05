from __future__ import annotations

import streamlit as st

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import MIN_SCORE, TOP_K
from app.generator import generate_answer
from app.retriever import TfidfRetriever

st.set_page_config(page_title="Python Stdlib RAG", page_icon="🐍", layout="wide")


@st.cache_resource
def load_retriever() -> TfidfRetriever:
    return TfidfRetriever.from_files()


st.title("🐍 RAG по стандартной библиотеке Python")
st.caption("Гибридный TF-IDF-поиск: слова + символьные n-граммы. Ответ строится только из найденных источников.")

with st.sidebar:
    st.header("Настройки")
    top_k = st.slider("Количество источников", 1, 10, TOP_K)
    min_score = st.slider("Порог отказа", 0.0, 0.5, float(MIN_SCORE), 0.005)
    st.header("Demo-вопросы")
    demos = [
        "What is the difference between json.dump and json.dumps?",
        "How can I check whether a path exists with pathlib?",
        "What does collections.Counter do?",
        "Как приготовить борщ?",
    ]
    for demo in demos:
        st.code(demo, language=None)

try:
    retriever = load_retriever()
except FileNotFoundError:
    st.error("Индекс ещё не собран. Выполните: `uv run python scripts/build_index.py`")
    st.stop()

query = st.text_input(
    "Вопрос",
    placeholder="Например: What does collections.Counter do?",
)

if st.button("Найти ответ", type="primary", disabled=not query.strip()):
    result = generate_answer(query, retriever, top_k=top_k, min_score=min_score)
    if result["refused"]:
        st.warning(result["answer"])
    else:
        st.markdown(result["answer"])

    st.metric("Лучший score", f'{result["best_score"]:.3f}')
    st.subheader("Источники")
    for source in result["sources"]:
        title = source.get("title") or source.get("module") or source["doc_id"]
        with st.expander(f'{title} · score={source["score"]:.3f}'):
            st.write(f'**doc_id:** `{source["doc_id"]}`')
            st.write(f'**chunk_id:** `{source["chunk_id"]}`')
            st.write(f'**module:** `{source.get("module", "")}`')
            st.write(f'**source:** {source.get("source", "")}')
            st.write(source["text"])
