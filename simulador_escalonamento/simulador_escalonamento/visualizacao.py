from metricas import calcular_medias, calcular_utilizacao_cpu


def imprimir_gantt(gantt):
    print("\nDiagrama de Gantt:")

    topo = "|"
    régua = ""
    cursor_regua = 0

    for bloco in gantt:
        duracao = bloco['fim'] - bloco['inicio']
        rotulo = f"P{bloco['pid']}" if bloco['pid'] is not None else "ocioso"
        largura = max(len(rotulo) + 2, duracao * 2)

        topo += rotulo.center(largura) + "|"

        marca = str(bloco['inicio'])
        espacos = largura + 1 - (len(régua) - cursor_regua)
        régua += " " * max(0, espacos - len(marca)) + marca
        cursor_regua = len(régua)

    régua += " " * 2 + str(gantt[-1]['fim'])

    print(topo)
    print(régua)


def imprimir_io(processos):
    com_io = [p for p in sorted(processos, key=lambda x: x.pid) if p.historico_io]
    if not com_io:
        return
    print("\nPeríodos bloqueados em E/S:")
    for p in com_io:
        periodos = ", ".join(f"{b['inicio']}-{b['fim']}" for b in p.historico_io)
        print(f"  {p.nome}: {periodos}")


def imprimir_tabela_processos(processos):
    processos_ordenados = sorted(processos, key=lambda p: p.pid)

    cabecalho = (f"{'PID':<5}{'Nome':<10}{'Chegada':<10}{'Duração':<10}{'Prior.':<8}"
                 f"{'Início':<10}{'Término':<10}{'E/S':<6}{'Espera':<10}{'Retorno':<10}{'Resposta':<10}")
    print("\nTabela de resultados:")
    print(cabecalho)
    print("-" * len(cabecalho))

    for p in processos_ordenados:
        print(
            f"{p.pid:<5}{p.nome:<10}{p.tempo_chegada:<10}{p.duracao_original:<10}{p.prioridade:<8}"
            f"{p.tempo_inicio:<10}{p.tempo_termino:<10}{p.tempo_io_total:<6}{p.tempo_espera:<10}"
            f"{p.tempo_retorno:<10}{p.tempo_resposta:<10}"
        )


def imprimir_resumo(nome_algoritmo, gantt, processos):
    medias = calcular_medias(processos)
    utilizacao = calcular_utilizacao_cpu(gantt)

    print(f"\n===== Resultado: {nome_algoritmo} =====")
    imprimir_gantt(gantt)
    imprimir_io(processos)
    imprimir_tabela_processos(processos)

    print("\nMédias:")
    print(f"  Tempo médio de espera:   {medias['media_espera']:.2f}")
    print(f"  Tempo médio de retorno:  {medias['media_retorno']:.2f}")
    print(f"  Tempo médio de resposta: {medias['media_resposta']:.2f}")
    print(f"  Utilização da CPU:       {utilizacao:.1f}%")

    return medias, utilizacao


def imprimir_comparacao(resultados):
    print("\n===== Comparação entre algoritmos =====")
    largura_nome = max(24, max(len(nome) for nome in resultados) + 2)
    cabecalho = f"{'Algoritmo':<{largura_nome}}{'Espera méd.':<14}{'Retorno méd.':<14}{'Resposta méd.':<15}{'Uso CPU':<10}"
    print(cabecalho)
    print("-" * len(cabecalho))
    for nome, (medias, utilizacao) in resultados.items():
        print(
            f"{nome:<{largura_nome}}{medias['media_espera']:<14.2f}{medias['media_retorno']:<14.2f}"
            f"{medias['media_resposta']:<15.2f}{utilizacao:<10.1f}"
        )
