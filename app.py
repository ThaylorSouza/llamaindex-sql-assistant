import os
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import MetaData, create_engine
from llama_index.core import SQLDatabase, Settings, VectorStoreIndex
from llama_index.core.indices.struct_store.sql_query import SQLTableRetrieverQueryEngine
from llama_index.core.objects import ObjectIndex, SQLTableNodeMapping, SQLTableSchema
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.groq import Groq

load_dotenv()

st.set_page_config(page_title="LlamaIndex Text-to-SQL", page_icon="🗄️", layout="centered")
st.title("🗄️ Assistente Text-to-SQL")
st.caption("Faça perguntas em linguagem natural sobre o banco de dados `escola.db`.")


@st.cache_resource
def load_query_engine():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Defina a variável GROQ_API_KEY no arquivo .env ou nos Secrets do Streamlit.")

    Settings.llm = Groq(model="openai/gpt-oss-120b", api_key=api_key)
    Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-m3")

    engine = create_engine("sqlite:///escola.db")
    md_obj = MetaData()
    md_obj.reflect(engine)

    sql_db = SQLDatabase(engine)
    table_node_map = SQLTableNodeMapping(sql_db)
    table_schema_objs = [SQLTableSchema(table_name=t) for t in md_obj.tables.keys()]

    obj_index = ObjectIndex.from_objects(table_schema_objs, table_node_map, VectorStoreIndex)
    obj_retriever = obj_index.as_retriever(similarity_top_k=2)

    return SQLTableRetrieverQueryEngine(sql_db, obj_retriever)


# Barra lateral com exemplos prontos
with st.sidebar:
    st.header("Exemplos de perguntas")
    st.markdown(
        """
        - Quais estados mais frequentes na tabela Alunos?
        - Quantos professores de Física residem em São Paulo?
        - Qual a média das notas finais dos alunos por estado?
        - Quais disciplinas têm carga horária maior que 60 horas?
        """
    )

# Inicializa o motor de consulta
try:
    query_engine = load_query_engine()
except Exception as e:
    st.error(f"Erro ao inicializar o assistente: {e}")
    st.stop()

# Histórico do chat
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sql"):
            with st.expander("Ver SQL gerado"):
                st.code(msg["sql"], language="sql")

# Entrada do usuário
if prompt := st.chat_input("Digite sua pergunta sobre o banco de dados..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Consultando banco de dados..."):
            response = query_engine.query(prompt)
            answer = str(response)
            sql_query = response.metadata.get("sql_query", "")

        st.markdown(answer)
        if sql_query:
            with st.expander("Ver SQL gerado"):
                st.code(sql_query, language="sql")

    st.session_state.messages.append({"role": "assistant", "content": answer, "sql": sql_query})

