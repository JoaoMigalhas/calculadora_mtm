# =============================================================================
# app.py — ponto de entrada da Calculadora MTM
# Responsável apenas por: configurar a página, carregar os dados,
# inicializar o session_state e montar a navegação entre abas.
#
# Toda a lógica fica nos módulos:
#   modules/dados.py          → carregamento e ordenação do Excel
#   modules/calculos.py       → cálculos MTM (tempo, produtividade, meta)
#   modules/relatorio.py      → geração do relatório Excel
#   modules/ui/aba_config.py  → aba de configuração de unidades
#   modules/ui/aba_calculo.py → aba de adicionar ações
#   modules/ui/aba_resultados.py → aba de resultados
#
# Comando para rodar: streamlit run app.py
# =============================================================================

import os
import streamlit as st

from modules.dados             import carregar_dados, ordenar_tabelas
from modules.ui.aba_config     import render_aba_config
from modules.ui.aba_calculo    import render_aba_calculo
from modules.ui.aba_resultados import render_aba_resultados


# =============================================================================
# CONSTANTES
# =============================================================================
NOME_ARQUIVO = "MTM_Padrao.xlsx"


# =============================================================================
# 1. CONFIGURAÇÃO DA PÁGINA
# =============================================================================
st.set_page_config(page_title="Calculadora MTM", layout="wide", page_icon="🏭")


# =============================================================================
# 2. CARREGAMENTO DOS DADOS
# =============================================================================
if not os.path.exists(NOME_ARQUIVO):
    st.error(f"Arquivo '{NOME_ARQUIVO}' não encontrado! "
             f"Coloque-o na mesma pasta que o app.py.")
    st.stop()

df_mtm = carregar_dados(NOME_ARQUIVO)
if df_mtm is None:
    st.stop()

# Lista de tabelas ordenadas numericamente (N°1, N°2... N°10, N°11...)
TABELAS = ordenar_tabelas(df_mtm)


# =============================================================================
# 3. SESSION STATE — inicializa uma única vez
# O Streamlit re-executa o script inteiro a cada interação, então usamos
# session_state para persistir dados entre essas re-execuções
# =============================================================================
if "historico" not in st.session_state:
    st.session_state["historico"] = []   # ações MTM adicionadas pelo usuário

if "unidades" not in st.session_state:
    st.session_state["unidades"] = []    # hierarquia de unidades do produto


# =============================================================================
# 4. TÍTULO
# =============================================================================
st.title("🏭 Calculadora MTM")
st.caption("Methods-Time Measurement — Análise de produtividade por movimentos elementares")


# =============================================================================
# 5. ABAS PRINCIPAIS
# Cada aba é renderizada por sua função em modules/ui/
# =============================================================================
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


# =============================================================================
# 6. TABELA DE REFERÊNCIA MTM — expansível no rodapé
# =============================================================================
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
