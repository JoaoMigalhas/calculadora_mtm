# =============================================================================
# modules/ui/aba_config.py
# Renderiza a aba de Configuração de Unidades
# =============================================================================

import pandas as pd
import streamlit as st


def render_aba_config():
    """
    Aba onde o usuário cadastra a hierarquia de unidades do produto.
    Exemplo: Peça = 1, Caixa = 12, Pallet = 600

    Lê e escreve em st.session_state["unidades"] e st.session_state["historico"].
    Limpar unidades também limpa o histórico para evitar inconsistência
    (ações já adicionadas referenciam unidades que deixariam de existir).
    """
    st.subheader("Hierarquia de Unidades")
    st.markdown(
        "Defina as unidades do seu produto e **quantas peças base** cada uma contém. "
        "**Exemplo:** Peça = 1 · Caixa = 12 · Pallet = 600"
    )
    st.divider()

    # --- Formulário de cadastro ---
    u1, u2, u3 = st.columns([2, 2, 1])

    with u1:
        nova_nome = st.text_input(
            "Nome da unidade:",
            placeholder="Ex: Peça, Caixa, Pallet...",
            key="input_nome_unidade"
        )
    with u2:
        nova_qtd = st.number_input(
            "Quantidade de peças base:",
            min_value=1.0, value=1.0, step=1.0,
            key="input_qtd_unidade",
            help="Quantas peças base compõem essa unidade. Ex: 1 Caixa = 12 peças → digitar 12."
        )
    with u3:
        st.write(""); st.write("")
        btn_add = st.button("➕ Adicionar", use_container_width=True, key="btn_add_unidade")

    if btn_add:
        if not nova_nome.strip():
            st.warning("Digite um nome para a unidade.")
        elif nova_nome.strip() in [u["unidade"] for u in st.session_state["unidades"]]:
            st.warning(f"'{nova_nome.strip()}' já cadastrada.")
        else:
            st.session_state["unidades"].append({
                "unidade":    nova_nome.strip(),
                "quantidade": nova_qtd
            })
            st.rerun()

    st.divider()

    # --- Tabela de unidades cadastradas ---
    if st.session_state["unidades"]:
        df_u = pd.DataFrame(st.session_state["unidades"])
        df_u.columns = ["Unidade", "Qtd de peças base"]

        col_t, col_b = st.columns([4, 1])
        with col_t:
            st.dataframe(df_u, use_container_width=True, hide_index=True)
        with col_b:
            st.write("")
            if st.button("🗑️ Limpar tudo", use_container_width=True,
                         key="btn_limpar_unidades",
                         help="Remove todas as unidades e o histórico de ações"):
                st.session_state["unidades"]  = []
                st.session_state["historico"] = []
                st.rerun()
    else:
        st.info("Nenhuma unidade cadastrada. Adicione ao menos uma para liberar o cálculo.")
