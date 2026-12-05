def ler_operacoes_io(valor):
    """Converte a descrição de E/S em uma lista de tuplas (apos_cpu, duracao).

    Aceita texto no formato "2:3, 5:1" (após 2 unidades de CPU faz 3 de E/S,
    após 5 unidades de CPU faz 1 de E/S) ou uma lista já pronta [[2, 3], [5, 1]].
    """
    if not valor:
        return []
    if isinstance(valor, str):
        operacoes = []
        for parte in valor.replace(";", ",").split(","):
            parte = parte.strip()
            if not parte:
                continue
            if ":" not in parte:
                raise ValueError(f"E/S '{parte}' inválida, use o formato apos:duracao (ex: 2:3)")
            apos, duracao = parte.split(":", 1)
            operacoes.append((int(apos), int(duracao)))
        return operacoes
    return [(int(apos), int(duracao)) for apos, duracao in valor]


def formatar_operacoes_io(operacoes):
    return ", ".join(f"{apos}:{duracao}" for apos, duracao in operacoes)


class Processo:
    def __init__(self, pid, nome, tempo_chegada, duracao, prioridade=0, operacoes_io=None):
        self.pid = pid
        self.nome = nome
        self.tempo_chegada = tempo_chegada
        self.duracao_original = duracao
        self.prioridade = prioridade

        # Cada operação é (apos_cpu, duracao_io): depois de executar 'apos_cpu'
        # unidades de CPU, o processo bloqueia por 'duracao_io' unidades de tempo.
        self.operacoes_io = sorted(ler_operacoes_io(operacoes_io))
        self._validar_operacoes_io()

        self.resetar()

    def _validar_operacoes_io(self):
        vistos = set()
        for apos, duracao_io in self.operacoes_io:
            if not (0 < apos < self.duracao_original):
                raise ValueError(
                    f"{self.nome}: a E/S deve acontecer entre 1 e {self.duracao_original - 1} "
                    f"unidades de CPU executadas (recebido {apos})"
                )
            if duracao_io <= 0:
                raise ValueError(f"{self.nome}: a duração da E/S precisa ser maior que zero")
            if apos in vistos:
                raise ValueError(f"{self.nome}: duas E/S no mesmo ponto ({apos})")
            vistos.add(apos)

    def resetar(self):
        self.tempo_restante = self.duracao_original
        self.tempo_inicio = None
        self.tempo_termino = None
        self.tempo_espera = None
        self.tempo_retorno = None
        self.tempo_resposta = None

        self.idx_proxima_io = 0      # qual operação de E/S é a próxima
        self.fim_io = None           # instante em que a E/S atual termina
        self.historico_io = []       # blocos {'inicio', 'fim'} em que ficou bloqueado

    @property
    def cpu_executada(self):
        return self.duracao_original - self.tempo_restante

    @property
    def tempo_io_total(self):
        return sum(duracao for _, duracao in self.operacoes_io)

    def deve_fazer_io(self):
        """True se o processo acabou de atingir o ponto da próxima E/S."""
        return (self.idx_proxima_io < len(self.operacoes_io) and
                self.cpu_executada == self.operacoes_io[self.idx_proxima_io][0])

    def proxima_rajada(self):
        """Quanto de CPU o processo usa até a próxima E/S (ou até terminar)."""
        if self.idx_proxima_io < len(self.operacoes_io):
            return self.operacoes_io[self.idx_proxima_io][0] - self.cpu_executada
        return self.tempo_restante

    def iniciar_io(self, tempo_atual):
        _, duracao_io = self.operacoes_io[self.idx_proxima_io]
        self.idx_proxima_io += 1
        self.fim_io = tempo_atual + duracao_io
        self.historico_io.append({'inicio': tempo_atual, 'fim': self.fim_io})

    def clonar(self):
        return Processo(self.pid, self.nome, self.tempo_chegada,
                         self.duracao_original, self.prioridade, list(self.operacoes_io))

    def __repr__(self):
        return f"Processo(pid={self.pid}, nome={self.nome!r}, chegada={self.tempo_chegada}, duracao={self.duracao_original}, io={self.operacoes_io})"
