# 🔍 OnchainWatcher

**AI-powered multi-chain token analysis agent system**

OnchainWatcher uses a coordinated multi-agent pipeline to analyze EVM token contracts for risk indicators, holder concentration, and liquidity depth. Built for speed, accuracy, and cost transparency.

---

## ✨ Features

- **Multi-Agent Analysis** — 3 specialized agents (Risk, Holder, Liquidity) orchestrated by a central coordinator
- **Smart Contract Risk Detection** — honeypot, mint, pause, blacklist, proxy pattern detection
- **Holder Concentration Analysis** — Gini coefficient, whale detection, top-N concentration metrics
- **Liquidity Depth Scanning** — multi-DEX pool aggregation, lock status verification
- **Token Usage Tracking** — SQLite-backed cost monitoring per agent, per day, with breakdowns
- **CLI + REST API** — Rich terminal output with color-coded panels + FastAPI server for integration
- **Docker Ready** — single-command deployment with health checks

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────┐
│            OnchainWatcher CLI / API          │
├─────────────────────────────────────────────┤
│              Orchestrator Agent              │
│   (coordinates pipeline, computes verdict)   │
├──────────┬──────────┬───────────────────────┤
│  Risk    │  Holder  │  Liquidity            │
│  Agent   │  Agent   │  Agent                │
│          │          │                       │
│ honeypot │ gini     │ pool aggregation      │
│ mint     │ whales   │ lock verification     │
│ pause    │ top-N    │ DEX breakdown         │
│ proxy    │ conc.    │ depth analysis        │
├──────────┴──────────┴───────────────────────┤
│         Token Usage Tracker (SQLite)         │
│   per-agent cost · daily summaries · totals  │
├─────────────────────────────────────────────┤
│       EVM RPC Layer (web3 + eth-abi)         │
└─────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### CLI Usage

```bash
# Install
pip install -r requirements.txt

# Analyze a token
python -m src.cli analyze 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain ethereum

# Check token usage
python -m src.cli usage

# Save report to JSON
python -m src.cli analyze 0x... -o report.json
```

### Docker Deployment

```bash
# Clone and configure
git clone https://github.com/OxNolan/onchainwatcher.git
cd onchainwatcher
cp .env.example .env
cp config.example.yaml config.yaml

# Build and run
docker-compose up -d

# Health check
curl http://localhost:8080/health
```

### API Usage

```bash
# Analyze via REST
curl -X POST http://localhost:8080/analyze \
  -H "Content-Type: application/json" \
  -d '{"address": "0xdAC17F958D2ee523a2206206994597C13D831ec7", "chain": "ethereum"}'

# Token usage stats
curl http://localhost:8080/usage
```

---

## 📊 Terminal Output

### Token Analysis Report

![Token Analysis](proofs/01-token-analysis.png)

### Agent Orchestration

![Agent Orchestration](proofs/02-agent-orchestration.png)

### Token Usage Tracking

![Token Usage](proofs/03-token-usage.png)

### Risk Detection Detail

![Risk Detection](proofs/04-risk-detection.png)

---

## 🔧 Configuration

Copy `config.example.yaml` to `config.yaml` and customize:

```yaml
rpc_url: "https://eth.llamarpc.com"   # RPC endpoint
chain: "ethereum"                       # Default chain
db_path: "onchainwatcher.db"           # SQLite path
model_provider: "xiaomi"                # AI provider
model_name: "MiMo-VL-7B-RL"           # Model name
api_port: 8080                          # API port
whale_threshold: 1.0                    # Whale = ≥1% supply
```

---

## 📁 Project Structure

```
onchainwatcher/
├── src/
│   ├── agents/
│   │   ├── risk.py          # Smart contract risk detection
│   │   ├── holder.py        # Holder concentration analysis
│   │   ├── liquidity.py     # Liquidity depth scanning
│   │   └── orchestrator.py  # Multi-agent coordinator
│   ├── core/
│   │   ├── config.py        # Configuration loader
│   │   └── tracker.py       # SQLite token usage tracker
│   ├── models/
│   │   └── __init__.py      # Data models (TokenInfo, reports)
│   └── cli.py               # Click CLI with Rich output
├── server.py                 # FastAPI REST server
├── setup.py                  # Package setup
├── requirements.txt
├── config.example.yaml
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── proofs/                   # Terminal screenshots
```

---

## 🤖 Agent Pipeline

Each agent runs independently and returns structured reports:

| Agent | Input | Output | Score Weight |
|-------|-------|--------|-------------|
| **Risk** | Token address + ABI | Risk score, honeypot/mint/pause/blacklist flags | 40% |
| **Holder** | Token address + holder list | Gini coeff, whale count, top-N% | 30% |
| **Liquidity** | Token address + pool data | Total USD, lock %, DEX breakdown | 30% |

**Verdict Formula:**
```
overall = risk_score × 0.4
        + (100 - top10_pct) × 0.3
        + min(100, liquidity_usd / 10000) × 0.3
```

| Score | Verdict |
|-------|---------|
| ≥ 70 | ✅ SAFE |
| 45–69 | ⚠️ CAUTION |
| < 45 | 🚫 AVOID |

---

## 📈 Token Usage Tracking

Every analysis is logged to SQLite with per-agent granularity:

```bash
# View usage
python -m src.cli usage

# Via API
curl http://localhost:8080/usage
```

Tracks: input tokens, output tokens, cost per call, daily summaries, agent breakdowns.

---

## 📝 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- Built with [Xiaomi MiMo](https://github.com/XiaomiMiMo/MiMo) V2.5 Pro as the reasoning backbone
- Terminal UI powered by [Rich](https://github.com/Textualize/rich)
- API layer built with [FastAPI](https://fastapi.tiangolo.com/)
