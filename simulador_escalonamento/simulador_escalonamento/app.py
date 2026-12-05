import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Timer
from urllib.parse import urlparse

from processo import Processo, formatar_operacoes_io
from escalonadores import ALGORITMOS
from metricas import calcular_medias, calcular_utilizacao_cpu

PASTA_WEB = Path(__file__).parent / "web"
PORTA = 8000

TIPOS_DE_ARQUIVO = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
}


def _processo_para_json(p):
    return {
        "pid": p.pid,
        "nome": p.nome,
        "chegada": p.tempo_chegada,
        "duracao": p.duracao_original,
        "prioridade": p.prioridade,
        "inicio": p.tempo_inicio,
        "termino": p.tempo_termino,
        "espera": p.tempo_espera,
        "retorno": p.tempo_retorno,
        "resposta": p.tempo_resposta,
        "io": formatar_operacoes_io(p.operacoes_io),
        "tempo_io": p.tempo_io_total,
        "historico_io": p.historico_io,
    }


def _json_para_processos(lista_json):
    return [
        Processo(
            int(item["pid"]),
            str(item.get("nome") or f"P{item['pid']}"),
            int(item["chegada"]),
            int(item["duracao"]),
            int(item.get("prioridade", 0)),
            item.get("io"),
        )
        for item in lista_json
    ]


def _rodar_algoritmo(chave_algoritmo, processos, parametros):
    info = ALGORITMOS[chave_algoritmo]

    if info["precisa_config_mlfq"]:
        quantums = tuple(parametros.get("quantums") or (4, 8, 16))
        aging = parametros.get("aging")
        gantt, resultado = info["funcao"](processos, quantums, aging)
    elif info["precisa_quantum"]:
        quantum = int(parametros.get("quantum") or 2)
        gantt, resultado = info["funcao"](processos, quantum)
    else:
        gantt, resultado = info["funcao"](processos)

    medias = calcular_medias(resultado)
    utilizacao = calcular_utilizacao_cpu(gantt)

    return {
        "algoritmo": chave_algoritmo,
        "nome_completo": info["nome_completo"],
        "gantt": gantt,
        "processos": [_processo_para_json(p) for p in sorted(resultado, key=lambda x: x.pid)],
        "medias": medias,
        "utilizacao": utilizacao,
    }


class ManipuladorDeRequisicoes(BaseHTTPRequestHandler):
    def log_message(self, formato, *args):
        pass 

    def _responder_json(self, dados, status=200):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _responder_erro(self, mensagem, status=400):
        self._responder_json({"erro": mensagem}, status=status)

    def do_GET(self):
        caminho = urlparse(self.path).path
        if caminho == "/":
            caminho = "/index.html"

        arquivo = (PASTA_WEB / caminho.lstrip("/")).resolve()

        if PASTA_WEB.resolve() not in arquivo.parents and arquivo != PASTA_WEB.resolve():
            self._responder_erro("Não encontrado", status=404)
            return

        if not arquivo.is_file():
            self._responder_erro("Não encontrado", status=404)
            return

        tipo = TIPOS_DE_ARQUIVO.get(arquivo.suffix, "application/octet-stream")
        conteudo = arquivo.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(conteudo)))
        self.end_headers()
        self.wfile.write(conteudo)

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        corpo_bruto = self.rfile.read(tamanho) if tamanho else b"{}"

        try:
            dados = json.loads(corpo_bruto or b"{}")
        except json.JSONDecodeError:
            self._responder_erro("JSON inválido no corpo da requisição.")
            return

        try:
            if self.path == "/api/simular":
                self._api_simular(dados)
            elif self.path == "/api/comparar":
                self._api_comparar(dados)
            else:
                self._responder_erro("Rota não encontrada.", status=404)
        except (KeyError, ValueError, TypeError) as erro:
            self._responder_erro(f"Entrada inválida: {erro}")

    def _api_simular(self, dados):
        processos = _json_para_processos(dados["processos"])
        if not processos:
            self._responder_erro("Cadastre ao menos um processo antes de simular.")
            return

        algoritmo = dados["algoritmo"]
        if algoritmo not in ALGORITMOS:
            self._responder_erro(f"Algoritmo desconhecido: {algoritmo}")
            return

        parametros = dados.get("parametros", {})
        resultado = _rodar_algoritmo(algoritmo, processos, parametros)
        self._responder_json(resultado)

    def _api_comparar(self, dados):
        processos_json = dados["processos"]
        if not processos_json:
            self._responder_erro("Cadastre ao menos um processo antes de comparar.")
            return

        parametros = dados.get("parametros", {})
        resultados = {}
        for chave in ALGORITMOS:
            processos = _json_para_processos(processos_json)
            resultados[chave] = _rodar_algoritmo(chave, processos, parametros)

        self._responder_json({"resultados": resultados, "ordem": list(ALGORITMOS.keys())})


class Servidor(ThreadingHTTPServer):
    # Cada conexão é atendida em uma thread própria: uma conexão ociosa
    # (ex.: preconnect do navegador) não bloqueia mais as outras requisições.
    daemon_threads = True

    def handle_error(self, request, client_address):
        # Ignora conexões fechadas pelo navegador (F5, aba fechada, etc.).
        import sys
        erro = sys.exc_info()[1]
        if isinstance(erro, (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


def iniciar_servidor():
    servidor = Servidor(("localhost", PORTA), ManipuladorDeRequisicoes)
    url = f"http://localhost:{PORTA}"
    print(f"Simulador rodando em {url}")
    print("Pressione Ctrl+C para encerrar.")

    Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando o servidor...")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    iniciar_servidor()
