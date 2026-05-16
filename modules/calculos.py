# =============================================================================
# modules/calculos.py
# Toda a lógica de cálculo MTM — sem nenhuma dependência do Streamlit
# Funções puras: recebem dados, retornam resultados
# =============================================================================


def calcular_acao(linha_mtm, freq: float, qtd: float, fator_unidade: float) -> dict:
    """
    Calcula o custo de tempo de uma ação MTM por peça base.

    Lógica:
      1. Converte frequência de % para decimal (100% → 1.0)
      2. Multiplica o tempo base por frequência e quantidade → tempo bruto do movimento
      3. Divide pelo fator da unidade → dilui o tempo pelas peças atendidas
         Ex: mover 1 pallet (600 peças) leva X seg → cada peça custou X ÷ 600 seg

    Parâmetros:
      linha_mtm     — linha do DataFrame com os campos TMU, Segundos, Minutos
      freq          — frequência em % (ex: 100.0)
      qtd           — quantidade ou distância (ex: 2.0)
      fator_unidade — quantas peças base a unidade contém (ex: 600 para pallet)

    Retorna dict com tmu_por_peca, seg_por_peca, min_por_peca
    """
    freq_decimal = freq / 100

    tmu_bruto = linha_mtm["TMU"]      * freq_decimal * qtd
    seg_bruto = linha_mtm["Segundos"] * freq_decimal * qtd

    # Proteção contra divisão por zero
    if fator_unidade <= 0:
        fator_unidade = 1

    tmu_por_peca = tmu_bruto / fator_unidade
    seg_por_peca = seg_bruto / fator_unidade
    min_por_peca = seg_por_peca / 60

    return {
        "TMU/peca": round(tmu_por_peca, 4),
        "Seg/peca": round(seg_por_peca, 4),
        "Min/peca": round(min_por_peca, 6),
    }


def calcular_produtividade(tempo_ciclo_min: float, unidades: list) -> list[dict]:
    """
    Dado o tempo de ciclo em min/peça e a lista de unidades cadastradas,
    retorna a produtividade e tempo por unidade para cada unidade.

    Parâmetros:
      tempo_ciclo_min — soma de Min/peca de todas as ações
      unidades        — lista de dicts {"unidade": str, "quantidade": float}

    Retorna lista de dicts com: unidade, fator, tempo_min, tempo_seg, prod_hora
    """
    resultado = []
    for u in unidades:
        nome_u  = u["unidade"]
        fator_u = u["quantidade"]

        # Proteção contra divisão por zero
        tempo_u = tempo_ciclo_min * fator_u if fator_u > 0 else 0
        prod_u  = round(60 / tempo_u, 1) if tempo_u > 0 else 0

        resultado.append({
            "unidade":   nome_u,
            "fator":     int(fator_u),
            "tempo_min": round(tempo_u, 4),
            "tempo_seg": round(tempo_u * 60, 2),
            "prod_hora": prod_u,
        })
    return resultado


def calcular_meta(tempo_ciclo_min: float, quantidade: float, fator: float) -> dict:
    """
    Calcula o tempo necessário para atingir uma meta de produção.

    Parâmetros:
      tempo_ciclo_min — tempo por peça base em minutos
      quantidade      — meta desejada na unidade escolhida
      fator           — peças base por unidade

    Retorna dict com pecas_totais, tempo_min, tempo_horas
    """
    pecas_totais = quantidade * fator
    tempo_min    = tempo_ciclo_min * pecas_totais
    tempo_horas  = tempo_min / 60

    return {
        "pecas_totais": pecas_totais,
        "tempo_min":    round(tempo_min, 2),
        "tempo_horas":  round(tempo_horas, 2),
    }
