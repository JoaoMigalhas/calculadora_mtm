# Comando para rodar: streamlit run app.py

import os
import streamlit as st

from modules.dados             import carregar_dados, ordenar_tabelas
from modules.ui.aba_config     import render_aba_config
from modules.ui.aba_calculo    import render_aba_calculo
from modules.ui.aba_resultados import render_aba_resultados

# CONSTANTES
NOME_ARQUIVO = "MTM_Padrao.xlsx"


# CONFIGURAÇÃO DA PÁGINA
st.set_page_config(page_title="Calculadora MTM", layout="wide", page_icon="🏭")

# CARREGAMENTO DOS DADOS
if not os.path.exists(NOME_ARQUIVO):
    st.error(f"Arquivo '{NOME_ARQUIVO}' não encontrado! "
             f"Coloque-o na mesma pasta que o app.py.")
    st.stop()

df_mtm = carregar_dados(NOME_ARQUIVO)
if df_mtm is None:
    st.stop()

# Lista de tabelas ordenadas numericamente
TABELAS = ordenar_tabelas(df_mtm)


# SESSION STATE — inicializa uma única vez
if "historico" not in st.session_state:
    st.session_state["historico"] = []   # ações MTM adicionadas pelo usuário

if "unidades" not in st.session_state:
    st.session_state["unidades"] = []    # hierarquia de unidades do produto

# TÍTULO
st.title("🏭 Calculadora MTM")
st.caption("Methods-Time Measurement — Análise de produtividade por movimentos elementares")

# ABAS PRINCIPAIS
aba_config, aba_calculo, aba_resultados = st.tabs([
    "⚙️ Configuração de Unidades",
    "➕ Adicionar Ações",
    "📊 Resultados e Produtividade",
])

with aba_config:
    render_aba_config()

with aba_calculo:
    render_aba_calculo(df_mtm, TABELAS)

with aba_resultados:
    render_aba_resultados()

# TABELA DE REFERÊNCIA MTM — rodapé
st.divider()
with st.expander("📋 Consultar tabela de referência MTM completa"):
    rotulos  = [t.split(" - ")[0] for t in TABELAS]
    abas_ref = st.tabs(rotulos)

    for aba_ref, nome_tab in zip(abas_ref, TABELAS):
        with aba_ref:
            df_ref = df_mtm[df_mtm["Tabela"] == nome_tab][
                ["Grupo", "Subgrupo", "Descricao", "Codigo", "TMU", "Segundos", "Minutos"]
            ]
            st.caption(nome_tab)
            st.dataframe(df_ref, use_container_width=True, hide_index=True)
