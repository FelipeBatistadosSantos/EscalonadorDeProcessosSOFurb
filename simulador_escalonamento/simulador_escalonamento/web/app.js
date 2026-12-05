const PALETA_PROCESSOS = ["#f2a93b", "#4fd6c4", "#c792ea", "#7ec8e3", "#f16565", "#8bd17c", "#e8a0bf", "#d9c46a"];

const NOMES_ALGORITMOS = {
  FCFS: "FCFS",
  SJF: "SJF",
  PRIO_NP: "Prioridade (NP)",
  PRIO_P: "Prioridade (P)",
  RR: "Round Robin",
  MLFQ: "MLFQ",
};

let processos = [];  
let proximoPid = 1;

function corDoProcesso(pid) {
  return PALETA_PROCESSOS[pid % PALETA_PROCESSOS.length];
}

function mostrarToast(mensagem, tipo = "ok") {
  const toast = document.getElementById("toast");
  toast.textContent = mensagem;
  toast.className = "toast visivel" + (tipo === "erro" ? " erro" : "");
  clearTimeout(mostrarToast._timer);
  mostrarToast._timer = setTimeout(() => {
    toast.classList.remove("visivel");
  }, 3200);
}

async function chamarApi(rota, corpo) {
  const resposta = await fetch(rota, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  const dados = await resposta.json();
  if (!resposta.ok) {
    throw new Error(dados.erro || "Erro desconhecido no servidor.");
  }
  return dados;
}

function adicionarProcesso({ nome, chegada, duracao, prioridade, io }) {
  const pid = proximoPid++;
  processos.push({
    pid,
    nome: nome && nome.trim() ? nome.trim() : `P${pid}`,
    chegada,
    duracao,
    prioridade: prioridade || 0,
    io: (io || "").trim(),
  });
  renderizarTabelaProcessos();
}

// Valida o texto de E/S ("2:3, 5:1"). Retorna uma mensagem de erro ou null se estiver ok.
function validarIo(texto, duracao) {
  if (!texto.trim()) return null;
  const vistos = new Set();
  for (const parte of texto.split(/[,;]/).map((x) => x.trim()).filter(Boolean)) {
    const m = parte.match(/^(\d+)\s*:\s*(\d+)$/);
    if (!m) return `E/S "${parte}" inválida. Use o formato após:duração (ex: 2:3).`;
    const apos = Number(m[1]);
    const dur = Number(m[2]);
    if (apos <= 0 || apos >= duracao) return `A E/S precisa acontecer entre 1 e ${duracao - 1} unidades de CPU (recebido ${apos}).`;
    if (dur <= 0) return "A duração da E/S precisa ser maior que zero.";
    if (vistos.has(apos)) return `Duas E/S no mesmo ponto (${apos}).`;
    vistos.add(apos);
  }
  return null;
}

function removerProcesso(pid) {
  processos = processos.filter((p) => p.pid !== pid);
  renderizarTabelaProcessos();
}

function limparProcessos() {
  if (processos.length === 0) return;
  if (!confirm(`Isso vai apagar os ${processos.length} processos cadastrados. Confirma?`)) return;
  processos = [];
  proximoPid = 1;
  renderizarTabelaProcessos();
  esconderResultados();
}

function gerarProcessosAleatorios(quantidade = 5) {
  for (let i = 0; i < quantidade; i++) {
    const duracao = 1 + Math.floor(Math.random() * 7);
    // ~40% dos processos com duração >= 2 fazem uma E/S no meio da execução
    let io = "";
    if (duracao >= 2 && Math.random() < 0.4) {
      const apos = 1 + Math.floor(Math.random() * (duracao - 1));
      io = `${apos}:${1 + Math.floor(Math.random() * 5)}`;
    }
    adicionarProcesso({
      nome: null,
      chegada: Math.floor(Math.random() * 10),
      duracao,
      prioridade: 1 + Math.floor(Math.random() * 5),
      io,
    });
  }
  mostrarToast(`${quantidade} processos gerados.`);
}

function renumerarPids() {
  processos.forEach((p) => { p.pid = proximoPid++; });
}

function salvarCenario() {
  if (processos.length === 0) {
    mostrarToast("Nenhum processo para salvar.", "erro");
    return;
  }
  const conteudo = JSON.stringify(processos, null, 2);
  const blob = new Blob([conteudo], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "cenario.json";
  link.click();
  URL.revokeObjectURL(link.href);
}

function carregarCenario(arquivo) {
  const leitor = new FileReader();
  leitor.onload = () => {
    try {
      const novos = JSON.parse(leitor.result);
      if (!Array.isArray(novos)) throw new Error("formato inesperado");
      processos = novos.map((p) => ({
        pid: 0, 
        nome: p.nome || "P",
        chegada: Number(p.chegada) || 0,
        duracao: Number(p.duracao) || 1,
        prioridade: Number(p.prioridade) || 0,
        io: typeof p.io === "string" ? p.io : "",
      }));
      proximoPid = 1;
      renumerarPids();
      renderizarTabelaProcessos();
      mostrarToast(`${processos.length} processos carregados.`);
    } catch (erro) {
      mostrarToast("Arquivo inválido.", "erro");
    }
  };
  leitor.readAsText(arquivo);
}

function renderizarTabelaProcessos() {
  const corpo = document.getElementById("corpo-tabela-processos");
  document.getElementById("contador-processos").textContent = processos.length;

  if (processos.length === 0) {
    corpo.innerHTML = `<tr class="tabela__vazio"><td colspan="7">Nenhum processo cadastrado ainda.</td></tr>`;
    return;
  }

  corpo.innerHTML = [...processos]
    .sort((a, b) => a.pid - b.pid)
    .map(
      (p) => `
      <tr>
        <td><span class="tabela__cor-pid" style="background:${corDoProcesso(p.pid)}"></span>${p.pid}</td>
        <td>${p.nome}</td>
        <td>${p.chegada}</td>
        <td>${p.duracao}</td>
        <td>${p.prioridade}</td>
        <td>${p.io || "—"}</td>
        <td><button class="botao-remover" data-pid="${p.pid}" title="Remover">&times;</button></td>
      </tr>`
    )
    .join("");

  corpo.querySelectorAll(".botao-remover").forEach((botao) => {
    botao.addEventListener("click", () => removerProcesso(Number(botao.dataset.pid)));
  });
}

function atualizarCamposDeParametro() {
  const algoritmo = document.getElementById("select-algoritmo").value;
  document.getElementById("parametros-rr").hidden = algoritmo !== "RR";
  document.getElementById("parametros-mlfq").hidden = algoritmo !== "MLFQ";
}

function coletarParametros() {
  const aging = Number(document.getElementById("campo-mlfq-aging").value);
  return {
    quantum: Number(document.getElementById("campo-quantum").value) || 2,
    quantums: [
      Number(document.getElementById("campo-mlfq-q0").value) || 4,
      Number(document.getElementById("campo-mlfq-q1").value) || 8,
      Number(document.getElementById("campo-mlfq-q2").value) || 16,
    ],
    aging: aging > 0 ? aging : null,
  };
}

function renderizarGantt(gantt, nomesPorPid) {
  const container = document.getElementById("gantt");
  const regua = document.getElementById("gantt-regua");
  const duracaoTotal = gantt[gantt.length - 1].fim - gantt[0].inicio || 1;

  container.innerHTML = gantt
    .map((bloco) => {
      const duracao = bloco.fim - bloco.inicio;
      const proporcao = (duracao / duracaoTotal) * 100;
      if (bloco.pid === null) {
        return `<div class="gantt__bloco gantt__bloco--ocioso" style="flex:${proporcao}" title="CPU ociosa (${bloco.inicio} a ${bloco.fim})">ocioso</div>`;
      }
      const nome = nomesPorPid[bloco.pid] || `P${bloco.pid}`;
      return `<div class="gantt__bloco" style="flex:${proporcao}; background:${corDoProcesso(bloco.pid)}" title="${nome} (${bloco.inicio} a ${bloco.fim})">${nome}</div>`;
    })
    .join("");

  regua.innerHTML = gantt
    .map((bloco) => {
      const duracao = bloco.fim - bloco.inicio;
      const proporcao = (duracao / duracaoTotal) * 100;
      return `<span class="gantt-regua__marca" style="flex:${proporcao}">${bloco.inicio}</span>`;
    })
    .join("") + `<span class="gantt-regua__marca" style="flex:0 0 auto">${gantt[gantt.length - 1].fim}</span>`;
}

// Uma trilha por processo que fez E/S, alinhada com o Gantt da CPU.
function renderizarLinhasIo(gantt, processosResultado) {
  const container = document.getElementById("gantt-io");
  const comIo = processosResultado.filter((p) => p.historico_io && p.historico_io.length > 0);
  if (comIo.length === 0) {
    container.hidden = true;
    container.innerHTML = "";
    return;
  }

  const inicioTotal = gantt[0].inicio;
  const duracaoTotal = gantt[gantt.length - 1].fim - inicioTotal || 1;

  container.hidden = false;
  container.innerHTML =
    `<div class="gantt-io__titulo">Bloqueado em E/S</div>` +
    comIo
      .map((p) => {
        const blocos = p.historico_io
          .map((b) => {
            const esquerda = ((b.inicio - inicioTotal) / duracaoTotal) * 100;
            const largura = ((b.fim - b.inicio) / duracaoTotal) * 100;
            return `<div class="gantt-io__bloco" style="left:${esquerda}%; width:${largura}%; background-color:${corDoProcesso(p.pid)}" title="${p.nome} em E/S (${b.inicio} a ${b.fim})">${p.nome} E/S</div>`;
          })
          .join("");
        return `<div class="gantt-io__trilha">${blocos}</div>`;
      })
      .join("");
}

function renderizarMetricas(medias, utilizacao) {
  const grade = document.getElementById("grade-metricas");
  const itens = [
    { valor: medias.media_espera.toFixed(2), legenda: "espera média" },
    { valor: medias.media_retorno.toFixed(2), legenda: "retorno médio" },
    { valor: medias.media_resposta.toFixed(2), legenda: "resposta média" },
    { valor: `${utilizacao.toFixed(1)}%`, legenda: "utilização da CPU" },
  ];
  grade.innerHTML = itens
    .map((item) => `<div class="metrica"><div class="metrica__valor">${item.valor}</div><div class="metrica__legenda">${item.legenda}</div></div>`)
    .join("");
}

function renderizarTabelaResultado(processosResultado) {
  const corpo = document.getElementById("corpo-tabela-resultado");
  corpo.innerHTML = processosResultado
    .map(
      (p) => `
      <tr>
        <td><span class="tabela__cor-pid" style="background:${corDoProcesso(p.pid)}"></span>${p.pid}</td>
        <td>${p.nome}</td>
        <td>${p.chegada}</td>
        <td>${p.duracao}</td>
        <td>${p.inicio}</td>
        <td>${p.termino}</td>
        <td>${p.tempo_io || 0}</td>
        <td>${p.espera}</td>
        <td>${p.retorno}</td>
        <td>${p.resposta}</td>
      </tr>`
    )
    .join("");
}

function esconderResultados() {
  document.getElementById("painel-resultado").hidden = true;
  document.getElementById("painel-comparacao").hidden = true;
  document.getElementById("painel-vazio").hidden = false;
}

async function executarAlgoritmoSelecionado() {
  if (processos.length === 0) {
    mostrarToast("Cadastre ao menos um processo antes de executar.", "erro");
    return;
  }

  const algoritmo = document.getElementById("select-algoritmo").value;
  const parametros = coletarParametros();

  try {
    const resultado = await chamarApi("/api/simular", { processos, algoritmo, parametros });

    document.getElementById("painel-vazio").hidden = true;
    document.getElementById("painel-comparacao").hidden = true;
    document.getElementById("painel-resultado").hidden = false;
    document.getElementById("titulo-resultado").textContent = `Resultado — ${resultado.nome_completo}`;

    const nomesPorPid = Object.fromEntries(resultado.processos.map((p) => [p.pid, p.nome]));
    renderizarGantt(resultado.gantt, nomesPorPid);
    renderizarLinhasIo(resultado.gantt, resultado.processos);
    renderizarMetricas(resultado.medias, resultado.utilizacao);
    renderizarTabelaResultado(resultado.processos);
  } catch (erro) {
    mostrarToast(erro.message, "erro");
  }
}

async function compararTodosOsAlgoritmos() {
  if (processos.length === 0) {
    mostrarToast("Cadastre ao menos um processo antes de comparar.", "erro");
    return;
  }

  const parametros = coletarParametros();

  try {
    const resposta = await chamarApi("/api/comparar", { processos, parametros });

    document.getElementById("painel-vazio").hidden = true;
    document.getElementById("painel-resultado").hidden = true;
    document.getElementById("painel-comparacao").hidden = false;

    const resultados = resposta.ordem.map((chave) => resposta.resultados[chave]);
    const maiorEspera = Math.max(...resultados.map((r) => r.medias.media_espera), 1);

    document.getElementById("comparacao-barras").innerHTML = resultados
      .map((r) => {
        const proporcao = (r.medias.media_espera / maiorEspera) * 100;
        return `
          <div class="comparacao-linha">
            <div class="comparacao-linha__nome">${NOMES_ALGORITMOS[r.algoritmo]}</div>
            <div class="comparacao-linha__trilha"><div class="comparacao-linha__barra" style="width:${proporcao}%"></div></div>
            <div class="comparacao-linha__valor">${r.medias.media_espera.toFixed(1)}</div>
          </div>`;
      })
      .join("");

    document.getElementById("corpo-tabela-comparacao").innerHTML = resultados
      .map(
        (r) => `
        <tr>
          <td>${r.nome_completo}</td>
          <td>${r.medias.media_espera.toFixed(2)}</td>
          <td>${r.medias.media_retorno.toFixed(2)}</td>
          <td>${r.medias.media_resposta.toFixed(2)}</td>
          <td>${r.utilizacao.toFixed(1)}%</td>
        </tr>`
      )
      .join("");
  } catch (erro) {
    mostrarToast(erro.message, "erro");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  renderizarTabelaProcessos();
  atualizarCamposDeParametro();

  document.getElementById("select-algoritmo").addEventListener("change", atualizarCamposDeParametro);

  document.getElementById("form-processo").addEventListener("submit", (evento) => {
    evento.preventDefault();
    const nome = document.getElementById("campo-nome").value;
    const chegada = Number(document.getElementById("campo-chegada").value);
    const duracao = Number(document.getElementById("campo-duracao").value);
    const prioridade = Number(document.getElementById("campo-prioridade").value);
    const io = document.getElementById("campo-io").value;

    if (Number.isNaN(chegada) || chegada < 0 || Number.isNaN(duracao) || duracao <= 0) {
      mostrarToast("Chegada não pode ser negativa e duração deve ser maior que zero.", "erro");
      return;
    }

    const erroIo = validarIo(io, duracao);
    if (erroIo) {
      mostrarToast(erroIo, "erro");
      return;
    }

    adicionarProcesso({ nome, chegada, duracao, prioridade, io });
    document.getElementById("campo-nome").value = "";
    document.getElementById("campo-io").value = "";
    document.getElementById("campo-nome").focus();
  });

  document.getElementById("btn-limpar").addEventListener("click", limparProcessos);
  document.getElementById("btn-aleatorios").addEventListener("click", () => gerarProcessosAleatorios(5));
  document.getElementById("btn-salvar-cenario").addEventListener("click", salvarCenario);
  document.getElementById("input-carregar-cenario").addEventListener("change", (evento) => {
    if (evento.target.files.length > 0) carregarCenario(evento.target.files[0]);
    evento.target.value = "";
  });

  document.getElementById("btn-executar").addEventListener("click", executarAlgoritmoSelecionado);
  document.getElementById("btn-comparar").addEventListener("click", compararTodosOsAlgoritmos);
});
