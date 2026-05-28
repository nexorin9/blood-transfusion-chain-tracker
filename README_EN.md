# Blood Transfusion Chain Tracker

A full-chain event traceability system for blood transfusion processes. Tracks the complete timeline from blood bank issuance → transport → ward receipt → transfusion start → transfusion end. When a transfusion reaction occurs, the system can quickly reconstruct the event chain, flag suspicious steps, and generate incident reports compliant with the medical affairs department requirements.

## Features

- **Event Traceability**: Complete recording of all node events in the transfusion process
- **Timeline Reconstruction**: Reassembles discrete events into transfusion chains in chronological order
- **Breakpoint Detection**: Automatically flags time anomalies (e.g., issuance to receipt exceeding 30 minutes)
- **Reaction Analysis**: Correlates transfusion reaction records with event chains to analyze possible causes
- **Alert Engine**: Configurable rules for automatic anomaly detection
- **Report Generation**: Generates incident investigation reports in medical affairs department format
- **Statistical Analysis**: Transfusion business statistics by department/time dimension
- **Data Export**: Supports CSV/JSON/Markdown export

## Tech Stack

- Python 3.10+
- SQLite (local database)
- Rich (CLI output formatting)
- Jinja2 (report template rendering)
- python-dateutil (date processing)

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Generate Sample Data

```bash
python -m src.sample_data
```

### View Transfusion Chains

```bash
python -m src.cli list-chains
python -m src.cli view-chain --bag-id BT20240501001
```

### Query Events

```bash
python -m src.cli search --date-from 2024-05-01 --date-to 2024-05-31
```

### Generate Statistics Report

```bash
python -m src.cli stats --period month
```

### Transfusion Reaction Analysis

```bash
python -m src.cli reaction-report
```

## Command Reference

| Command | Description |
|---------|-------------|
| list-chains | List all transfusion chain summaries |
| view-chain | View complete timeline of specified blood bag |
| search | Multi-condition event search |
| stats | Generate transfusion business statistics report |
| reaction-report | Transfusion reaction special analysis view |
| dept-stats | Department-level transfusion metrics |
| trend | Transfusion business time trend analysis |
| import | Import event data from CSV/JSON |
| batch-import | Batch import multiple files |
| alert | Scan and output alert information |

## Configuration

The system supports configuration via `config.yaml`:

- Event interval threshold (default 30 minutes)
- Alert rules
- Department mapping

Use `--init-config` to generate the default configuration file.

## Project Structure

```
blood-transfusion-chain-tracker/
├── src/                    # Source code
│   ├── models.py          # Data models
│   ├── database.py        # Database operations
│   ├── timeline.py        # Timeline reconstruction engine
│   ├── reaction_analyzer.py # Transfusion reaction analyzer
│   ├── rules_engine.py     # Alert rules engine
│   ├── query.py           # Query builder
│   ├── cli.py              # CLI main program
│   ├── exporter.py        # Data export
│   ├── validator.py       # Data validator
│   ├── config.py          # Configuration management
│   ├── trend.py           # Trend analysis
│   └── alerter.py         # Alert management
├── templates/              # Report templates
│   ├── report_template.html
│   └── timeline_template.html
├── tests/                 # Test files
├── data/                   # Data directory (created at runtime)
└── requirements.txt       # Dependency list
```

## Data Notes

Sample data has been anonymized for demonstration purposes only. Actual deployment requires integration with hospital information systems.

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
