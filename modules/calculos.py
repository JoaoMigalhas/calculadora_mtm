def calcular_acao(linha_mtm, freq: float, qtd: float, fator_unidade: float) -> dict:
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
    pecas_totais = quantidade * fator
    tempo_min    = tempo_ciclo_min * pecas_totais
    tempo_horas  = tempo_min / 60

    return {
        "pecas_totais": pecas_totais,
        "tempo_min":    round(tempo_min, 2),
        "tempo_horas":  round(tempo_horas, 2),
    }
