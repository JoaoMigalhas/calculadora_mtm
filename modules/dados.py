# =============================================================================
# modules/dados.py
# Responsável por carregar e validar o Excel MTM_Padrao.xlsx
# =============================================================================

import re
import pandas as pd
import streamlit as st

ABA_DADOS = "MTM"


@st.cache_data
def carregar_dados(caminho: str) -> pd.DataFrame | None:
    """
    Lê a aba 'MTM' do Excel e retorna um DataFrame com as colunas:
    Tabela | Grupo | Subgrupo | Descricao | Codigo | TMU | Segundos | Minutos

    A estrutura já é plana (sem células mescladas), então a leitura
    é direta — sem parâmetros extras de header ou nrows.
    Subgrupos vazios ficam como string vazia "" (já tratado no Excel).
    """
    try:
        df = pd.read_excel(caminho, sheet_name=ABA_DADOS)

        # Normaliza os nomes das colunas: sem espaços extras
        df.columns = [str(c).strip() for c in df.columns]

        # Valida se todas as colunas esperadas existem
        colunas_esperadas = ["Tabela", "Grupo", "Subgrupo", "Descricao",
                             "Codigo", "TMU", "Segundos", "Minutos"]
        faltando = [c for c in colunas_esperadas if c not in df.columns]
        if faltando:
            st.error(f"Colunas não encontradas no Excel: {faltando}. "
                     f"Verifique se o arquivo está correto.")
            return None

        # Garante que Subgrupo nunca seja NaN — substitui por string vazia
        df["Subgrupo"] = df["Subgrupo"].fillna("")

        # Remove linhas completamente vazias
        df = df.dropna(subset=["Tabela", "Codigo"])

        return df

    except FileNotFoundError:
        st.error(f"Arquivo '{caminho}' não encontrado! "
                 f"Coloque-o na mesma pasta que o app.py.")
        return None
    except Exception as e:
        st.error(f"Erro ao ler o arquivo: {e}")
        return None


def ordenar_tabelas(df: pd.DataFrame) -> list[str]:
    """
    Retorna a lista de tabelas únicas ordenadas numericamente pelo número
    após 'N°'. Sem isso sorted() ordenaria como texto: N°1, N°10, N°2...
    """
    def _num(nome: str) -> int:
        m = re.search(r"N[°o](\d+)", nome)
        return int(m.group(1)) if m else 999

    return sorted(df["Tabela"].unique().tolist(), key=_num)
