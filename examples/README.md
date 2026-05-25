# Example usage for OnchainWatcher

## Analyze a token (CLI)

```bash
python -m src.cli analyze 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain ethereum
```

## Analyze with JSON output

```bash
python -m src.cli analyze 0x... -o report.json
```

## Check token usage

```bash
python -m src.cli usage
```

## API examples

```bash
# Health check
curl http://localhost:8080/health

# Analyze token
curl -X POST http://localhost:8080/analyze \
  -H "Content-Type: application/json" \
  -d '{"address": "0xdAC17F958D2ee523a2206206994597C13D831ec7"}'

# Get usage stats
curl http://localhost:8080/usage
```
