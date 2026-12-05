# Simulador de Escalonamento de Processos

## Sobre o projeto

**Alunos: Felipe Batista dos Santos, Maria Luíza Tomio e Maria Luysa de Souza. Quinta-feira, Noturno.**
**Turma: CMP.185.0.3**

O Simulador de Escalonamento de Processos é uma aplicação desenvolvida em Python com o objetivo de demonstrar, de maneira prática e visual, o funcionamento dos algoritmos de escalonamento de processos utilizados em Sistemas Operacionais.

A aplicação permite simular e comparar diferentes algoritmos de escalonamento, analisar o comportamento dos processos, visualizar períodos de entrada e saída (E/S), identificar momentos de ociosidade da CPU e avaliar métricas de desempenho.

O projeto disponibiliza duas interfaces de execução: uma interface web e uma interface via terminal.

## Funcionalidades

- Simulação de seis algoritmos de escalonamento.
- Visualização da execução dos processos por meio do gráfico de Gantt.
- Visualização dos períodos de entrada e saída (E/S).
- Identificação dos períodos de ociosidade da CPU.
- Comparação de desempenho entre os algoritmos.
- Carregamento de cenários de simulação em formato JSON.
- Execução via navegador ou terminal.

## Tecnologias utilizadas

- Python 3.7+
- HTML
- JSON
- Git

O projeto utiliza exclusivamente a biblioteca padrão do Python, não sendo necessária a instalação de dependências externas.

## Pré-requisitos

Antes de executar o projeto, certifique-se de possuir:

- [Git](https://git-scm.com/downloads)
- [Python 3.7 ou superior](https://www.python.org/downloads/)

### Windows

Realize a instalação do Git e do Python pelos respectivos sites oficiais.

Durante a instalação do Python, marque a opção `Add python.exe to PATH`.

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install git python3
```

### macOS

Execute o comando abaixo e aceite a instalação das ferramentas de linha de comando, caso necessário:

```bash
git --version
```

Instale o Python por meio do site oficial.

### Verificação da instalação

```bash
git --version
python --version
```

No Linux e macOS:

```bash
python3 --version
```

## Instalação do projeto

Clone o repositório:

```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
```

Acesse o diretório do projeto:

```bash
cd REPOSITORIO
```

Os comandos de execução devem ser realizados no diretório que contém o arquivo `app.py`.

## Como executar

### Interface Web

Execute o seguinte comando:

```bash
python app.py
```

No Linux e macOS:

```bash
python3 app.py
```

A aplicação será disponibilizada no endereço:

http://localhost:8000

Para encerrar a execução do servidor, pressione `Ctrl + C` no terminal.

### Interface via Terminal

Para executar o simulador diretamente pelo terminal:

```bash
python main.py
```

No Linux e macOS:

```bash
python3 main.py
```

## Cenários de simulação

O projeto disponibiliza cenários de exemplo na pasta `cenarios/`, permitindo testar diferentes comportamentos dos processos.

| Cenário | Descrição |
|---|---|
| `cenarioIO.json` | Simulação de processos com operações de entrada e saída (E/S). |
| `cenarioOciosa.json` | Simulação com períodos de ociosidade da CPU. |

### Teste sugerido

1. Execute o arquivo `app.py`.
2. Acesse a interface web.
3. Clique em **Carregar cenário**.
4. Selecione o arquivo `cenarios/cenarioIO.json`.
5. Escolha um algoritmo de escalonamento.
6. Clique em **Executar**.
7. Analise o gráfico de Gantt, os períodos de E/S e as métricas apresentadas.
8. Clique em **Comparar todos** para executar os seis algoritmos utilizando os mesmos processos.

Para analisar períodos de ociosidade da CPU, repita o procedimento utilizando o arquivo `cenarios/cenarioOciosa.json`.

## Principais arquivos e diretórios

```text
.
├── app.py
├── main.py
└── cenarios/
    ├── cenarioIO.json
    └── cenarioOciosa.json
```

| Arquivo ou diretório | Descrição |
|---|---|
| `app.py` | Ponto de entrada da interface web. |
| `main.py` | Ponto de entrada da interface via terminal. |
| `cenarios/` | Diretório destinado aos cenários de simulação em formato JSON. |

## Solução de problemas

| Problema | Solução |
|---|---|
| Comando `python` não reconhecido | No Windows, utilize `py` ou reinstale o Python adicionando-o ao PATH. No Linux e macOS, utilize `python3`. |
| `can't open file 'app.py'` | Verifique se o terminal está no diretório correto do projeto. |
| Porta 8000 em uso | Encerre outra execução do simulador utilizando `Ctrl + C` no terminal correspondente. |
| Página sem resposta | Acesse `http://localhost:8000` em vez de abrir diretamente o arquivo `index.html`. |

## Objetivo acadêmico

O projeto possui finalidade educacional, buscando proporcionar uma compreensão prática dos conceitos de escalonamento de processos em Sistemas Operacionais.

Por meio da simulação e da comparação entre algoritmos, é possível analisar diferentes estratégias de utilização da CPU, identificar suas características e compreender seus impactos no desempenho do sistema.

---

Projeto desenvolvido para fins acadêmicos na área de Ciência da Computação — Sistemas Operacionais.
