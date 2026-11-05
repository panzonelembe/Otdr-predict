# OTDR Predict — Monitorização e Previsão de Falhas em Fibra Óptica

Sistema inteligente para monitorização de enlaces de fibra óptica, diagnóstico preditivo de anomalias estruturais e antecipação de falhas de conectividade com base em medições de Reflectometria Óptica no Domínio do Tempo (**OTDR**). O projeto combina modelos de *Machine Learning* (Random Forest e XGBoost) e um sistema determinístico de regras para calcular níveis de risco e emitir alertas operacionais.

> **Aviso de Rigor Metodológico:** O conjunto de dados em exploração é **100% simulado/sintético** (`data/synthetic/`). Destina-se a validar computacionalmente a metodologia preditiva e a arquitetura ponta a ponta, não constituindo garantia de desempenho em redes operacionais reais (ver [docs/limitacoes.md](docs/limitacoes.md)). A API emite expressamente este aviso no endpoint `GET /meta` e o frontend exibe um banner regulamentar em todas as vistas.

---

## Estrutura do Repositório

```text
.
├── backend/
│   ├── app/                 # API REST (FastAPI, rotas, dependências e base SQLite)
│   ├── ml/                  # Simulador óptico, features causais, splits, treino e serving
│   │   ├── artifacts/       # Métricas consolidadas, importâncias e modelos
│   │   ├── models/          # Baseline pericial por regras determinísticas
│   │   └── simulator/       # Geração física estocástica dos 8 cenários OTDR
│   ├── tests/               # Suíte de testes automatizados pytest (53 testes aprovados)
│   └── requirements.txt     # Dependências Python do backend
├── data/
│   └── synthetic/           # Dataset simulado (CSV e metadados JSON)
├── docs/
│   ├── capitulo3/           # Capítulo III - Metodologia (Dissertação), figuras e scripts
│   ├── contrato-de-dados.md # Esquema e contrato formal de dados
│   └── limitacoes.md        # Limitações declaradas do método e simulação
├── otdr-predict-front/      # Frontend web (Next.js 16, React 19, Tailwind CSS v4)
├── requirements.txt         # Dependências Python da raiz do projeto
├── start-dev.sh             # Script de inicialização integrada (Linux / macOS)
└── start-dev.ps1            # Script equivalente para Windows PowerShell
```

---

## Como Instalar

### Pré-requisitos
- **Python 3.10 ou superior** (testado e validado em Python 3.10.12);
- **Node.js 18+** e gestor de pacotes (`npm` ou `pnpm`).

### 1. Configurar o Ambiente Python (Backend e ML)

Na raiz do projeto:

```bash
# Criar o ambiente virtual
python3 -m venv .venv

# Ativar o ambiente virtual
# No Linux/macOS:
source .venv/bin/activate
# No Windows PowerShell:
# .venv\Scripts\Activate.ps1

# Atualizar o pip e instalar as dependências
pip install --upgrade pip
pip install -r requirements.txt

# Configurar variáveis de ambiente do backend
cp backend/.env.example backend/.env
```

### 2. Configurar o Frontend (Next.js)

```bash
cd otdr-predict-front
npm install
cp .env.example .env.local
cd ..
```

---

## Como Executar

### Opção 1: Arranque Integrado com Script (Recomendado)

* **Linux / macOS:**
  ```bash
  chmod +x start-dev.sh
  ./start-dev.sh
  ```

* **Windows PowerShell:**
  ```powershell
  .\start-dev.ps1
  ```

### Opção 2: Arranque Manual em Terminais Separados

1. **Terminal 1 — Backend (FastAPI):**
   ```bash
   source .venv/bin/activate
   cd backend
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

2. **Terminal 2 — Frontend (Next.js):**
   ```bash
   cd otdr-predict-front
   npm run dev
   ```

### Acessos Locais
* **Aplicação Web:** [http://localhost:3000](http://localhost:3000)
* **API REST:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
* **Documentação Interativa da API (Swagger/OpenAPI):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **Verificação de Saúde:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## Testes Automatizados

A suíte de testes valida a integridade do simulador, causalidade das features, rotas da API, persistência SQLite e tolerância a falhas:

```bash
source .venv/bin/activate
cd backend
pytest -v
```
*(Todos os 53 testes automatizados estão atualmente aprovados).*

---

## Licença e Autoria

Projeto desenvolvido para fins de dissertação e investigação científica no domínio das telecomunicações e inteligência artificial aplicada.
