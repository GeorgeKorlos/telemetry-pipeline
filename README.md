# Telemetry Pipeline  
[![PyPI version](https://img.shields.io/pypi/v/telemetry-pipeline?color=blue)](https://test.pypi.org/project/telemetry-pipeline/)  
[![Python](https://img.shields.io/badge/python-3.12+-brightgreen.svg)](https://www.python.org/downloads/release/python-3120/)  
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)  
[![Docker Image](https://img.shields.io/badge/docker-available-blue?logo=docker)](https://hub.docker.com/)  

**Version 0.1.0** — Modular ETL + anomaly-scoring framework for telemetry simulation and analytics.

---

### 🧩 Overview
`telemetry-pipeline` processes synthetic sensor data through validation, normalization, enrichment, feature computation, scoring, and alert generation.  
It demonstrates clean production architecture: logging, metrics, Pydantic configs, persistence, packaging, and Docker reproducibility.

---

### 🚀 Features
- Modular generator-based pipeline (`ingest → compute → pipeline → store`)
- Pydantic + `pydantic-settings` configuration system
- Feature extraction + sigmoid-based health scoring
- SQLite + JSONL + Parquet persistence
- CLI for benchmarking and reporting
- Docker- and PyPI-ready build

---

### ⚙️ Installation
From **PyPI (Test)**  
```bash
pip install telemetry-pipeline
```

From **source**  
```bash
git clone https://github.com/GeorgeKorlos/telemetry-pipeline.git
cd telemetry-pipeline
pip install -e .
```

---

### 💻 CLI Usage
```bash
telemetry initdb          # Initialize database schema
telemetry bench           # Run benchmark simulation
telemetry report          # Generate Markdown summary report
```

---

### 🐳 Docker Usage
```bash
# Run benchmark
docker run --rm telemetry-pipeline bench

# Generate report (with persistent volumes)
docker run --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/reports:/app/reports \
  telemetry-pipeline report
```

---

### 📊 Example Output
```
Benchmark complete: 100000 events in 17.18s → 5821.1 EPS
Report written to reports/summary.md
```

---

### 🧠 Project Structure
```
src/telemetry/
├── cli/          # CLI commands (Click)
├── ingest/       # Event models and producers
├── compute/      # Feature extraction and scoring
├── pipeline/     # Stage orchestration
├── store/        # Persistence and reporting
└── utils/        # Logging, decorators, metrics
```

---

### 🧾 License
MIT License © 2025 George Korlos  

---

### 🔗 References
- **TestPyPI**: [telemetry-pipeline v0.1.0](https://test.pypi.org/project/telemetry-pipeline/)  
- **Docker**: `docker pull telemetry-pipeline:latest` *(local build example)*  
- **GitHub Repo**: [GeorgeKorlos/telemetry-pipeline](https://github.com/GeorgeKorlos/telemetry-pipeline)
