# =============================================================================
# modules/ui/aba_calculo.py
# Renderiza a aba de Adicionar Ações MTM
# =============================================================================

import pandas as pd
import streamlit as st
from modules.calculos import calcular_acao


def render_aba_calculo(df_mtm: pd.DataFrame, tabelas: list[str]):
    """
    Aba com filtro em cascata para selecionar movimentos MTM e adicioná-los
    ao histórico com frequência, quantidade e unidade atendida.

    Filtros em cascata:
      Tabela → Grupo → Subgrupo → Movimento

    Cada nível filtra o DataFrame e popula o próximo selectbox.
    Só aparece se houver ao menos uma unidade cadastrada.

    Parâmetros:
      df_mtm  — DataFrame completo carregado do Excel
      tabelas — lista de tabelas já ordenadas numericamente
    """
    st.subheader("Nova Ação MTM")

    if not st.session_state["unidades"]:
        st.warning("⚠️ Cadastre as unidades na aba "
                   "**⚙️ Configuração de Unidades** antes de adicionar ações.")
        return

    # -------------------------------------------------------------------------
    # PAINEL DE FILTROS — seleção hierárquica do movimento
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.markdown("**1. Selecione o tipo de movimento**")

        # Filtro 1 — Tabela
        tabela_escolhida = st.selectbox(
            "Tabela MTM:", tabelas, key="sel_tabela",
            help="Cada tabela corresponde a uma categoria de movimento da metodologia MTM."
        )
        df_tab = df_mtm[df_mtm["Tabela"] == tabela_escolhida]

        # Filtro 2 — Grupo (oculto se houver apenas um)
        grupos = df_tab["Grupo"].unique().tolist()
        if len(grupos) > 1:
            grupo_escolhido = st.selectbox("Grupo:", grupos, key="sel_grupo")
        else:
            grupo_escolhido = grupos[0]
        df_grupo = df_tab[df_tab["Grupo"] == grupo_escolhido]

        # Filtro 3 — Subgrupo (oculto se não existir)
        subgrupos = [s for s in df_grupo["Subgrupo"].unique().tolist() if s != ""]
        if subgrupos:
            subgrupo_escolhido = st.selectbox("Subgrupo:", subgrupos, key="sel_subgrupo")
            df_sub = df_grupo[df_grupo["Subgrupo"] == subgrupo_escolhido]
        else:
            df_sub = df_grupo

        df_sub = df_sub.reset_index(drop=True)

        # Filtro 4 — Movimento: código + descrição concatenados para facilitar leitura
        opcoes        = df_sub["Codigo"] + " — " + df_sub["Descricao"]
        mov_escolhido = st.selectbox("Movimento:", opcoes, key="sel_movimento")
        cod_escolhido = mov_escolhido.split(" — ")[0]
        linha_mtm     = df_sub[df_sub["Codigo"] == cod_escolhido].iloc[0]

        # Preview dos valores TMU do movimento selecionado
        p1, p2, p3 = st.columns(3)
        p1.metric("TMU",      f"{linha_mtm['TMU']}")
        p2.metric("Segundos", f"{linha_mtm['Segundos']:.2f}")
        p3.metric("Minutos",  f"{linha_mtm['Minutos']:.4f}")

    st.divider()

    # -------------------------------------------------------------------------
    # FORMULÁRIO DA AÇÃO
    # -------------------------------------------------------------------------
    with st.container(border=True):
        st.markdown("**2. Configure a ação**")

        f1, f2 = st.columns(2)

        with f1:
            nome_acao = st.text_input(
                "Nome da ação:",
                placeholder="Ex: Transportar pallet até a esteira...",
                key="input_nome_acao"
            )

        with f2:
            freq = st.number_input(
                "Frequência (%):",
                value=100.0, min_value=0.0, step=10.0,
                key="input_freq",
                help="100% = acontece sempre. 50% = acontece em metade dos ciclos."
            )
            qtd = st.number_input(
                "Quantidade / Distância:",
                value=1.0, min_value=0.0, step=0.5,
                key="input_qtd"
            )
            nomes_unidades = [u["unidade"] for u in st.session_state["unidades"]]
            unidade_acao   = st.selectbox(
                "Unidade atendida:",
                nomes_unidades,
                key="sel_unidade_acao",
                help="O tempo será dividido pelo fator dessa unidade. "
                     "Ex: 'Pallet' (600 peças) → tempo ÷ 600 = custo por peça."
            )

        # Preview do cálculo em tempo real antes de confirmar
        fator_prev = next(u["quantidade"] for u in st.session_state["unidades"]
                          if u["unidade"] == unidade_acao)
        seg_prev   = linha_mtm["Segundos"] * (freq / 100) * qtd / max(fator_prev, 1)
        min_prev   = seg_prev / 60
        st.caption(
            f"**Preview:** {linha_mtm['Segundos']} seg × {freq/100:.0%} × {qtd} ÷ "
            f"{int(fator_prev)} ({unidade_acao}) = "
            f"**{seg_prev:.4f} seg/peça** = **{min_prev:.6f} min/peça**"
        )

    # --- Botão de confirmação ---
    if st.button("✅ Adicionar ação à tabela", use_container_width=True, key="btn_add_acao"):
        if not nome_acao.strip():
            st.warning("Digite um nome para a ação.")
        else:
            fator_u    = next(u["quantidade"] for u in st.session_state["unidades"]
                              if u["unidade"] == unidade_acao)

            # Delega o cálculo para calculos.py — separação de responsabilidades
            calc = calcular_acao(linha_mtm, freq, qtd, fator_u)

            st.session_state["historico"].append({
                "Acao":      nome_acao.strip(),
                "Codigo":    cod_escolhido,
                "Unidade":   unidade_acao,
                "Fator":     int(fator_u),
                "Freq (%)":  freq,
                "Qtd":       qtd,
                "TMU/peca":  calc["TMU/peca"],
                "Seg/peca":  calc["Seg/peca"],
                "Min/peca":  calc["Min/peca"],
            })
            st.success(f"✅ Ação '{nome_acao.strip()}' adicionada!")
            st.rerun()

    # --- Histórico parcial para referência rápida ---
    if st.session_state["historico"]:
        st.divider()
        st.caption(f"**{len(st.session_state['historico'])} ação(ões) adicionada(s)** "
                   f"— veja os resultados na aba 📊")
        st.dataframe(
            pd.DataFrame(st.session_state["historico"]),
            use_container_width=True, hide_index=True
        )
        if st.button("🗑️ Limpar histórico", key="btn_limpar_hist_calc"):
            st.session_state["historico"] = []
            st.rerun()
