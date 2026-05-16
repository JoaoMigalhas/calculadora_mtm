# =============================================================================
# modules/ui/aba_resultados.py
# Renderiza a aba de Resultados e Produtividade
# =============================================================================

import pandas as pd
import streamlit as st
from datetime import datetime
from modules.calculos import calcular_produtividade, calcular_meta
from modules.relatorio import gerar_relatorio


def render_aba_resultados():
    """
    Aba com:
      - Tabela de ações registradas
      - Métricas de produtividade por unidade
      - Tabela comparativa entre todas as unidades
      - Calculadora de meta de produção
      - Botão de exportar relatório Excel
    """
    st.subheader("Resultados e Produtividade")

    if not st.session_state["historico"]:
        st.info("Adicione ações na aba **➕ Adicionar Ações** para ver os resultados aqui.")
        return

    if not st.session_state["unidades"]:
        st.warning("Nenhuma unidade configurada. Vá para **⚙️ Configuração de Unidades**.")
        return

    df_final        = pd.DataFrame(st.session_state["historico"])
    tempo_ciclo_min = df_final["Min/peca"].sum()

    # -------------------------------------------------------------------------
    # TABELA DE AÇÕES
    # -------------------------------------------------------------------------
    st.markdown("#### Ações registradas")
    st.dataframe(df_final, use_container_width=True, hide_index=True)
    st.divider()

    # -------------------------------------------------------------------------
    # MÉTRICAS POR UNIDADE
    # -------------------------------------------------------------------------
    st.markdown("#### Produtividade por unidade")

    # calcular_produtividade retorna lista com tempo e prod para cada unidade
    resultados = calcular_produtividade(tempo_ciclo_min, st.session_state["unidades"])

    cols = st.columns(1 + len(resultados))

    with cols[0]:
        st.metric(
            "⏱️ Tempo de ciclo",
            f"{tempo_ciclo_min:.4f} min/peça",
            help="Soma de Min/peca de todas as ações registradas."
        )

    for i, res in enumerate(resultados):
        with cols[i + 1]:
            st.metric(
                f"📦 {res['unidade']}/hora",
                f"{res['prod_hora']:.1f} {res['unidade']}/h",
                help=(f"60 ÷ ({tempo_ciclo_min:.6f} × {res['fator']}) "
                      f"= {res['prod_hora']:.1f} {res['unidade']}/h")
            )

    st.divider()

    # -------------------------------------------------------------------------
    # TABELA COMPARATIVA
    # -------------------------------------------------------------------------
    st.markdown("#### Comparativo entre unidades")

    linhas = []
    for res in resultados:
        linhas.append({
            "Unidade":                           res["unidade"],
            "Peças base":                        res["fator"],
            "Tempo/unidade (min)":               res["tempo_min"],
            "Tempo/unidade (seg)":               res["tempo_seg"],
            f"Produtividade ({res['unidade']}/h)": res["prod_hora"],
        })
    st.dataframe(pd.DataFrame(linhas), use_container_width=True, hide_index=True)

    st.divider()

    # -------------------------------------------------------------------------
    # CALCULADORA DE META
    # -------------------------------------------------------------------------
    st.markdown("#### 🎯 Meta de produção")

    nomes_meta = [u["unidade"] for u in st.session_state["unidades"]]
    m1, m2, m3 = st.columns(3)

    with m1:
        unidade_meta = st.selectbox("Unidade da meta:", nomes_meta, key="sel_meta")
    with m2:
        qtd_meta = st.number_input(
            "Quantidade desejada:", min_value=1.0, value=100.0, step=1.0
        )
    with m3:
        fator_meta = next(u["quantidade"] for u in st.session_state["unidades"]
                          if u["unidade"] == unidade_meta)

        # calcular_meta retorna dict com pecas_totais, tempo_min, tempo_horas
        meta = calcular_meta(tempo_ciclo_min, qtd_meta, fator_meta)

        st.write(""); st.write("")
        st.metric(
            f"Horas para {qtd_meta:.0f} {unidade_meta}(s)",
            f"{meta['tempo_horas']:.2f} h  ({meta['tempo_min']:.1f} min)",
            help=(f"{qtd_meta:.0f} × {int(fator_meta)} peças "
                  f"× {tempo_ciclo_min:.6f} min/peça")
        )

    st.divider()

    # -------------------------------------------------------------------------
    # AÇÕES DE CONTROLE E EXPORT
    # -------------------------------------------------------------------------
    if st.button("🗑️ Limpar histórico de ações", key="btn_limpar_hist_result"):
        st.session_state["historico"] = []
        st.rerun()

    st.divider()
    st.markdown("#### 💾 Exportar Relatório")

    nome_arquivo = f"Relatorio_MTM_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    bytes_rel    = gerar_relatorio(
        st.session_state["historico"],
        st.session_state["unidades"]
    )

    st.download_button(
        label="⬇️ Baixar relatório Excel",
        data=bytes_rel,
        file_name=nome_arquivo,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        help="Gera um Excel com as ações, resumo por unidade e comparativo de produtividade."
    )
