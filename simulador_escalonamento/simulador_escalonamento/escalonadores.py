from collections import deque


def _adicionar_bloco_gantt(gantt, pid, inicio, fim):
    if inicio == fim:
        return
    if gantt and gantt[-1]['pid'] == pid and gantt[-1]['fim'] == inicio:
        gantt[-1]['fim'] = fim
    else:
        gantt.append({'pid': pid, 'inicio': inicio, 'fim': fim})


# ---------------------------------------------------------------------------
# Funções auxiliares de E/S e finalização
# ---------------------------------------------------------------------------

def _finalizar(p, tempo_atual):
    p.tempo_termino = tempo_atual
    p.tempo_retorno = tempo_atual - p.tempo_chegada
    # Espera = tempo na fila de prontos. Tempo bloqueado em E/S não conta como espera.
    p.tempo_espera = p.tempo_retorno - p.duracao_original - p.tempo_io_total


def _liberar_io(bloqueados, ate_o_tempo, colocar_na_fila):
    """Devolve para a fila de prontos os processos cuja E/S já terminou."""
    terminaram = sorted((p for p in bloqueados if p.fim_io <= ate_o_tempo),
                        key=lambda p: (p.fim_io, p.pid))
    for p in terminaram:
        bloqueados.remove(p)
        colocar_na_fila(p)


def _proximo_evento(ordenados, idx_proxima_chegada, bloqueados):
    """Próximo instante em que algum processo fica pronto (chegada ou fim de E/S)."""
    candidatos = [p.fim_io for p in bloqueados]
    if idx_proxima_chegada < len(ordenados):
        candidatos.append(ordenados[idx_proxima_chegada].tempo_chegada)
    return min(candidatos)


# ---------------------------------------------------------------------------
# Algoritmos não-preemptivos (FCFS, SJF, Prioridade NP)
# Uma vez na CPU, o processo só sai quando termina OU quando pede E/S.
# ---------------------------------------------------------------------------

def _escalonar_nao_preemptivo(processos, criterio):
    pendentes = list(processos)
    for p in pendentes:
        p.pronto_em = p.tempo_chegada   # quando o processo (re)entra na fila de prontos

    tempo_atual = 0
    gantt = []
    concluidos = []

    while pendentes:
        disponiveis = [p for p in pendentes if p.pronto_em <= tempo_atual]

        if not disponiveis:
            proximo = min(p.pronto_em for p in pendentes)
            _adicionar_bloco_gantt(gantt, None, tempo_atual, proximo)
            tempo_atual = proximo
            continue

        p = min(disponiveis, key=criterio)

        if p.tempo_inicio is None:
            p.tempo_inicio = tempo_atual
            p.tempo_resposta = p.tempo_inicio - p.tempo_chegada

        # Executa até a próxima E/S ou até o fim do processo.
        rajada = p.proxima_rajada()
        inicio_execucao = tempo_atual
        tempo_atual += rajada
        p.tempo_restante -= rajada
        _adicionar_bloco_gantt(gantt, p.pid, inicio_execucao, tempo_atual)

        if p.tempo_restante == 0:
            _finalizar(p, tempo_atual)
            pendentes.remove(p)
            concluidos.append(p)
        else:
            # Saiu da CPU para fazer E/S; volta para a fila quando a E/S terminar.
            p.iniciar_io(tempo_atual)
            p.pronto_em = p.fim_io

    return gantt, concluidos


def escalonar_fcfs(processos):
    # Ordem de entrada na fila de prontos (chegada ou retorno da E/S).
    return _escalonar_nao_preemptivo(processos, lambda p: (p.pronto_em, p.tempo_chegada, p.pid))


def escalonar_sjf(processos):
    # Escolhe a menor próxima rajada de CPU (sem E/S, é a duração inteira).
    return _escalonar_nao_preemptivo(processos, lambda p: (p.proxima_rajada(), p.tempo_chegada, p.pid))


def escalonar_prioridade_nao_preemptivo(processos):
    return _escalonar_nao_preemptivo(processos, lambda p: (p.prioridade, p.tempo_chegada, p.pid))


# ---------------------------------------------------------------------------
# Algoritmos preemptivos (simulação unidade a unidade de tempo)
# ---------------------------------------------------------------------------

def escalonar_prioridade_preemptivo(processos):
    ordenados = sorted(processos, key=lambda p: (p.tempo_chegada, p.pid))
    n = len(ordenados)

    prontos = []
    bloqueados = []
    tempo_atual = 0
    idx_proxima_chegada = 0
    concluidos = 0
    gantt = []

    processo_atual = None
    inicio_bloco = 0

    def registrar_chegadas(ate_o_tempo):
        nonlocal idx_proxima_chegada
        while (idx_proxima_chegada < n and
               ordenados[idx_proxima_chegada].tempo_chegada <= ate_o_tempo):
            prontos.append(ordenados[idx_proxima_chegada])
            idx_proxima_chegada += 1
        _liberar_io(bloqueados, ate_o_tempo, prontos.append)

    registrar_chegadas(tempo_atual)

    while concluidos < n:
        registrar_chegadas(tempo_atual)

        if processo_atual is not None and prontos:
            melhor = min(prontos, key=lambda p: (p.prioridade, p.tempo_chegada, p.pid))
            if melhor.prioridade < processo_atual.prioridade:
                _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
                prontos.append(processo_atual)
                processo_atual = None

        if processo_atual is None:
            if not prontos:
                proximo = _proximo_evento(ordenados, idx_proxima_chegada, bloqueados)
                _adicionar_bloco_gantt(gantt, None, tempo_atual, proximo)
                tempo_atual = proximo
                continue

            processo_atual = min(prontos, key=lambda p: (p.prioridade, p.tempo_chegada, p.pid))
            prontos.remove(processo_atual)
            if processo_atual.tempo_inicio is None:
                processo_atual.tempo_inicio = tempo_atual
                processo_atual.tempo_resposta = tempo_atual - processo_atual.tempo_chegada
            inicio_bloco = tempo_atual

        tempo_atual += 1
        processo_atual.tempo_restante -= 1

        registrar_chegadas(tempo_atual)

        if processo_atual.tempo_restante == 0:
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            _finalizar(processo_atual, tempo_atual)
            concluidos += 1
            processo_atual = None

        elif processo_atual.deve_fazer_io():
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            processo_atual.iniciar_io(tempo_atual)
            bloqueados.append(processo_atual)
            processo_atual = None

    return gantt, ordenados


def escalonar_round_robin(processos, quantum):
    if quantum <= 0:
        raise ValueError("O quantum precisa ser maior que zero.")

    ordenados = sorted(processos, key=lambda p: (p.tempo_chegada, p.pid))
    n = len(ordenados)

    fila_prontos = deque()
    bloqueados = []
    tempo_atual = 0
    idx_proxima_chegada = 0
    concluidos = 0
    gantt = []

    processo_atual = None
    inicio_bloco = 0
    fatia_restante = 0

    def registrar_chegadas(ate_o_tempo):
        nonlocal idx_proxima_chegada
        while (idx_proxima_chegada < n and
               ordenados[idx_proxima_chegada].tempo_chegada <= ate_o_tempo):
            fila_prontos.append(ordenados[idx_proxima_chegada])
            idx_proxima_chegada += 1
        _liberar_io(bloqueados, ate_o_tempo, fila_prontos.append)

    registrar_chegadas(tempo_atual)

    while concluidos < n:
        if processo_atual is None:
            if not fila_prontos:
                proximo = _proximo_evento(ordenados, idx_proxima_chegada, bloqueados)
                _adicionar_bloco_gantt(gantt, None, tempo_atual, proximo)
                tempo_atual = proximo
                registrar_chegadas(tempo_atual)
                continue

            processo_atual = fila_prontos.popleft()
            if processo_atual.tempo_inicio is None:
                processo_atual.tempo_inicio = tempo_atual
                processo_atual.tempo_resposta = tempo_atual - processo_atual.tempo_chegada

            inicio_bloco = tempo_atual
            fatia_restante = min(quantum, processo_atual.tempo_restante)

        tempo_atual += 1
        processo_atual.tempo_restante -= 1
        fatia_restante -= 1

        registrar_chegadas(tempo_atual)

        if processo_atual.tempo_restante == 0:
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            _finalizar(processo_atual, tempo_atual)
            concluidos += 1
            processo_atual = None

        elif processo_atual.deve_fazer_io():
            # Libera a CPU antes do fim do quantum para fazer E/S.
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            processo_atual.iniciar_io(tempo_atual)
            bloqueados.append(processo_atual)
            processo_atual = None

        elif fatia_restante == 0:
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            fila_prontos.append(processo_atual)
            processo_atual = None

    return gantt, ordenados


def escalonar_mlfq(processos, quantums=(4, 8, 16), periodo_aging=None):
    if any(q <= 0 for q in quantums):
        raise ValueError("Todos os quantums precisam ser maiores que zero.")

    ordenados = sorted(processos, key=lambda p: (p.tempo_chegada, p.pid))
    n = len(ordenados)
    num_niveis = len(quantums)

    for p in ordenados:
        p.nivel_atual = 0
        p.entrou_na_fila = p.tempo_chegada

    filas = [deque() for _ in range(num_niveis)]
    bloqueados = []
    tempo_atual = 0
    idx_proxima_chegada = 0
    concluidos = 0
    gantt = []

    processo_atual = None
    nivel_execucao = None
    inicio_bloco = 0
    fatia_restante = 0

    def voltar_da_io(p):
        # Quem largou a CPU para fazer E/S não é rebaixado: volta para o mesmo nível.
        p.entrou_na_fila = p.fim_io
        filas[p.nivel_atual].append(p)

    def registrar_chegadas(ate_o_tempo):
        nonlocal idx_proxima_chegada
        while (idx_proxima_chegada < n and
               ordenados[idx_proxima_chegada].tempo_chegada <= ate_o_tempo):
            p = ordenados[idx_proxima_chegada]
            p.entrou_na_fila = p.tempo_chegada
            filas[0].append(p)
            idx_proxima_chegada += 1
        _liberar_io(bloqueados, ate_o_tempo, voltar_da_io)

    def maior_prioridade_disponivel():
        for nivel, fila in enumerate(filas):
            if fila:
                return nivel
        return None

    def aplicar_aging():
        # promove um nível quem esperou pelo menos 'periodo_aging' na fila atual
        for nivel in range(1, num_niveis):
            for p in list(filas[nivel]):
                if tempo_atual - p.entrou_na_fila >= periodo_aging:
                    filas[nivel].remove(p)
                    p.nivel_atual = nivel - 1
                    p.entrou_na_fila = tempo_atual
                    filas[nivel - 1].append(p)

    registrar_chegadas(tempo_atual)

    while concluidos < n:
        registrar_chegadas(tempo_atual)

        if periodo_aging:
            aplicar_aging()

        if processo_atual is not None:
            candidato = maior_prioridade_disponivel()
            if candidato is not None and candidato < nivel_execucao:
                _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
                processo_atual.entrou_na_fila = tempo_atual
                filas[nivel_execucao].appendleft(processo_atual)
                processo_atual = None

        if processo_atual is None:
            nivel_escolhido = maior_prioridade_disponivel()
            if nivel_escolhido is None:
                proximo = _proximo_evento(ordenados, idx_proxima_chegada, bloqueados)
                _adicionar_bloco_gantt(gantt, None, tempo_atual, proximo)
                tempo_atual = proximo
                continue

            processo_atual = filas[nivel_escolhido].popleft()
            nivel_execucao = nivel_escolhido
            if processo_atual.tempo_inicio is None:
                processo_atual.tempo_inicio = tempo_atual
                processo_atual.tempo_resposta = tempo_atual - processo_atual.tempo_chegada
            inicio_bloco = tempo_atual
            fatia_restante = min(quantums[nivel_execucao], processo_atual.tempo_restante)

        tempo_atual += 1
        processo_atual.tempo_restante -= 1
        fatia_restante -= 1

        registrar_chegadas(tempo_atual)

        if processo_atual.tempo_restante == 0:
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            _finalizar(processo_atual, tempo_atual)
            concluidos += 1
            processo_atual = None

        elif processo_atual.deve_fazer_io():
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            processo_atual.iniciar_io(tempo_atual)
            bloqueados.append(processo_atual)
            processo_atual = None

        elif fatia_restante == 0:
            _adicionar_bloco_gantt(gantt, processo_atual.pid, inicio_bloco, tempo_atual)
            novo_nivel = min(nivel_execucao + 1, num_niveis - 1)
            processo_atual.nivel_atual = novo_nivel
            processo_atual.entrou_na_fila = tempo_atual
            filas[novo_nivel].append(processo_atual)
            processo_atual = None

    return gantt, ordenados

ALGORITMOS = {
    "FCFS": {
        "nome_completo": "FCFS (First Come, First Served)",
        "preemptivo": False,
        "precisa_quantum": False,
        "precisa_config_mlfq": False,
        "funcao": escalonar_fcfs,
    },
    "SJF": {
        "nome_completo": "SJF (Shortest Job First)",
        "preemptivo": False,
        "precisa_quantum": False,
        "precisa_config_mlfq": False,
        "funcao": escalonar_sjf,
    },
    "PRIO_NP": {
        "nome_completo": "Prioridade (não-preemptiva)",
        "preemptivo": False,
        "precisa_quantum": False,
        "precisa_config_mlfq": False,
        "funcao": escalonar_prioridade_nao_preemptivo,
    },
    "PRIO_P": {
        "nome_completo": "Prioridade (preemptiva)",
        "preemptivo": True,
        "precisa_quantum": False,
        "precisa_config_mlfq": False,
        "funcao": escalonar_prioridade_preemptivo,
    },
    "RR": {
        "nome_completo": "Round Robin",
        "preemptivo": True,
        "precisa_quantum": True,
        "precisa_config_mlfq": False,
        "funcao": escalonar_round_robin,
    },
    "MLFQ": {
        "nome_completo": "MLFQ (Fila Multinível com Realimentação)",
        "preemptivo": True,
        "precisa_quantum": False,
        "precisa_config_mlfq": True,
        "funcao": escalonar_mlfq,
    },
}
