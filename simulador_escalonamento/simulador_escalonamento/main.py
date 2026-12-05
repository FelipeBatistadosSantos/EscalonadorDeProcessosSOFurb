import csv
import random

from processo import Processo, formatar_operacoes_io
from escalonadores import ALGORITMOS
from visualizacao import imprimir_resumo, imprimir_comparacao

processos = []            
proximo_pid = 1            

def cadastrar_manual():
    global proximo_pid
    print("\n-- Cadastro de processo --")
    try:
        nome = input("Nome do processo (ENTER para usar 'P<pid>'): ").strip()
        chegada = int(input("Tempo de chegada: "))
        duracao = int(input("Tempo de execução (burst): "))
        prioridade = input("Prioridade - menor número = mais prioritário (ENTER para 0): ").strip()
        prioridade = int(prioridade) if prioridade else 0
        io = input("E/S no formato apos:duracao, ex: 2:3 ou 2:3, 5:1 (ENTER = sem E/S): ").strip()
    except ValueError:
        print("Valor inválido. Cadastro cancelado.")
        return

    if duracao <= 0 or chegada < 0:
        print("Chegada não pode ser negativa e duração deve ser maior que zero.")
        return

    nome = nome or f"P{proximo_pid}"
    try:
        p = Processo(proximo_pid, nome, chegada, duracao, prioridade, io)
    except ValueError as erro:
        print(f"E/S inválida: {erro}. Cadastro cancelado.")
        return
    processos.append(p)
    print(f"Processo {p.nome} (pid={p.pid}) cadastrado com sucesso.")
    proximo_pid += 1


def gerar_aleatorios():
    global proximo_pid
    print("\n-- Geração aleatória de processos --")
    try:
        quantidade = int(input("Quantos processos gerar? "))
        chegada_max = int(input("Chegada máxima (ex: 10): "))
        duracao_max = int(input("Duração máxima (ex: 8): "))
    except ValueError:
        print("Valor inválido. Operação cancelada.")
        return

    if quantidade <= 0 or chegada_max < 0 or duracao_max <= 0:
        print("Valores precisam ser positivos (chegada máxima pode ser 0).")
        return

    for _ in range(quantidade):
        chegada = random.randint(0, chegada_max)
        duracao = random.randint(1, duracao_max)
        prioridade = random.randint(1, 5)
        p = Processo(proximo_pid, f"P{proximo_pid}", chegada, duracao, prioridade)
        processos.append(p)
        proximo_pid += 1

    print(f"{quantidade} processos gerados com sucesso.")


def listar_processos():
    if not processos:
        print("\nNenhum processo cadastrado ainda.")
        return
    print("\n-- Processos cadastrados --")
    print(f"{'PID':<5}{'Nome':<10}{'Chegada':<10}{'Duração':<10}{'Prioridade':<12}{'E/S':<10}")
    for p in sorted(processos, key=lambda x: x.pid):
        io = formatar_operacoes_io(p.operacoes_io) or "-"
        print(f"{p.pid:<5}{p.nome:<10}{p.tempo_chegada:<10}{p.duracao_original:<10}{p.prioridade:<12}{io:<10}")


def limpar_processos():
    global processos, proximo_pid
    if not processos:
        print("\nJá não há processos cadastrados.")
        return
    confirmacao = input(f"\nIsso vai apagar os {len(processos)} processos cadastrados. Confirma? (s/N): ").strip().lower()
    if confirmacao == "s":
        processos = []
        proximo_pid = 1
        print("Processos apagados. Contagem de PID reiniciada.")
    else:
        print("Operação cancelada.")


CAMPOS_CSV = ["pid", "nome", "tempo_chegada", "duracao_original", "prioridade"]
CAMPOS_CSV_OPCIONAIS = ["io"]  # arquivos antigos sem essa coluna continuam funcionando


def salvar_csv():
    if not processos:
        print("\nNenhum processo cadastrado para salvar.")
        return
    caminho = input("Nome do arquivo para salvar (ex: cenario1.csv): ").strip()
    if not caminho:
        print("Nome de arquivo inválido.")
        return
    if not caminho.endswith(".csv"):
        caminho += ".csv"

    try:
        with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS_CSV + CAMPOS_CSV_OPCIONAIS)
            escritor.writeheader()
            for p in sorted(processos, key=lambda x: x.pid):
                escritor.writerow({
                    "pid": p.pid,
                    "nome": p.nome,
                    "tempo_chegada": p.tempo_chegada,
                    "duracao_original": p.duracao_original,
                    "prioridade": p.prioridade,
                    "io": formatar_operacoes_io(p.operacoes_io),
                })
        print(f"{len(processos)} processos salvos em '{caminho}'.")
    except OSError as erro:
        print(f"Não foi possível salvar o arquivo: {erro}")


def carregar_csv():
    global proximo_pid
    caminho = input("Nome do arquivo para carregar (ex: cenario1.csv): ").strip()
    if not caminho:
        print("Nome de arquivo inválido.")
        return

    try:
        with open(caminho, newline="", encoding="utf-8") as arquivo:
            leitor = csv.DictReader(arquivo)
            faltando = set(CAMPOS_CSV) - set(leitor.fieldnames or [])
            if faltando:
                print(f"Arquivo inválido: faltam as colunas {sorted(faltando)}.")
                return

            novos = []
            for linha in leitor:
                novos.append(Processo(
                    int(linha["pid"]),
                    linha["nome"],
                    int(linha["tempo_chegada"]),
                    int(linha["duracao_original"]),
                    int(linha["prioridade"]),
                    linha.get("io") or None,
                ))
    except FileNotFoundError:
        print(f"Arquivo '{caminho}' não encontrado.")
        return
    except (ValueError, KeyError) as erro:
        print(f"Arquivo inválido ou corrompido: {erro}")
        return

    if not novos:
        print("O arquivo não continha nenhum processo.")
        return

    substituir = "s"
    if processos:
        substituir = input(
            f"Já existem {len(processos)} processos cadastrados. "
            f"Substituir (s) ou adicionar (a) aos {len(novos)} do arquivo? [s/a]: "
        ).strip().lower()

    if substituir == "s":
        processos.clear()

    for p in novos:
        p.pid = proximo_pid
        processos.append(p)
        proximo_pid += 1

    print(f"{len(novos)} processos carregados de '{caminho}'.")

def escolher_algoritmo():
    print("\nAlgoritmos disponíveis:")
    chaves = list(ALGORITMOS.keys())
    for i, chave in enumerate(chaves, start=1):
        print(f"  {i}) {ALGORITMOS[chave]['nome_completo']}")
    escolha = input("Escolha o número do algoritmo: ").strip()
    try:
        return chaves[int(escolha) - 1]
    except (ValueError, IndexError):
        print("Opção inválida.")
        return None


def pedir_configuracao_mlfq():
    print("\n-- Configuração do MLFQ (3 níveis) --")
    try:
        q0 = input("Quantum do nível 0 - mais alta prioridade (ENTER = 4): ").strip()
        q1 = input("Quantum do nível 1 (ENTER = 8): ").strip()
        q2 = input("Quantum do nível 2 - mais baixa prioridade (ENTER = 16): ").strip()
        aging = input("Período de aging, em unidades de tempo (ENTER = 15, 0 = desativar): ").strip()

        quantums = (
            int(q0) if q0 else 4,
            int(q1) if q1 else 8,
            int(q2) if q2 else 16,
        )
        periodo_aging = int(aging) if aging else 15
        periodo_aging = periodo_aging if periodo_aging > 0 else None
        return quantums, periodo_aging
    except ValueError:
        print("Valor inválido, usando configuração padrão (4, 8, 16 / aging=15).")
        return (4, 8, 16), 15


def executar(info, copia):
    if info["precisa_config_mlfq"]:
        quantums, periodo_aging = pedir_configuracao_mlfq()
        return info["funcao"](copia, quantums, periodo_aging)
    if info["precisa_quantum"]:
        try:
            quantum = int(input("Quantum (ex: 2): "))
        except ValueError:
            print("Quantum inválido, usando 2.")
            quantum = 2
        return info["funcao"](copia, quantum)
    return info["funcao"](copia)


def rodar_algoritmo():
    if not processos:
        print("\nCadastre processos antes de rodar uma simulação.")
        return

    chave = escolher_algoritmo()
    if chave is None:
        return

    info = ALGORITMOS[chave]
    copia = [p.clonar() for p in processos]

    gantt, resultado = executar(info, copia)
    imprimir_resumo(info["nome_completo"], gantt, resultado)


def comparar_algoritmos():
    if not processos:
        print("\nCadastre processos antes de comparar algoritmos.")
        return

    resultados = {}
    for chave, info in ALGORITMOS.items():
        print(f"\n>> Configurando: {info['nome_completo']}")
        copia = [p.clonar() for p in processos]
        gantt, resultado = executar(info, copia)
        medias, utilizacao = imprimir_resumo(info["nome_completo"], gantt, resultado)
        resultados[info["nome_completo"]] = (medias, utilizacao)

    imprimir_comparacao(resultados)


def menu():
    opcoes = {
        "1": ("Cadastrar processo manualmente", cadastrar_manual),
        "2": ("Gerar processos aleatórios", gerar_aleatorios),
        "3": ("Listar processos cadastrados", listar_processos),
        "4": ("Salvar processos em CSV", salvar_csv),
        "5": ("Carregar processos de um CSV", carregar_csv),
        "6": ("Limpar processos cadastrados", limpar_processos),
        "7": ("Rodar um algoritmo específico", rodar_algoritmo),
        "8": ("Comparar todos os algoritmos", comparar_algoritmos),
        "9": ("Sair", None),
    }

    while True:
        print("\n===== Simulador de Escalonamento de Processos (CLI) =====")
        for chave, (descricao, _) in opcoes.items():
            print(f"  {chave}) {descricao}")

        escolha = input("Escolha uma opção: ").strip()
        if escolha == "9":
            print("Encerrando o simulador. Até mais!")
            break

        acao = opcoes.get(escolha)
        if acao is None:
            print("Opção inválida.")
            continue

        acao[1]()


if __name__ == "__main__":
    menu()
