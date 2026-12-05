def calcular_medias(processos):
    n = len(processos)
    media_espera = sum(p.tempo_espera for p in processos) / n
    media_retorno = sum(p.tempo_retorno for p in processos) / n
    media_resposta = sum(p.tempo_resposta for p in processos) / n
    return {
        "media_espera": media_espera,
        "media_retorno": media_retorno,
        "media_resposta": media_resposta,
    }


def calcular_utilizacao_cpu(gantt):
    if not gantt:
        return 0.0
    tempo_total = gantt[-1]['fim'] - gantt[0]['inicio']
    if tempo_total == 0:
        return 0.0
    tempo_ocioso = sum(b['fim'] - b['inicio'] for b in gantt if b['pid'] is None)
    return 100 * (tempo_total - tempo_ocioso) / tempo_total
