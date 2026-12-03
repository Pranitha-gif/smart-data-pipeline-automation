# Smart Data Pipeline Automation

A simple, config-driven Python pipeline that automatically picks up CSV files,
validates them, cleans them, loads them into SQLite, and archives them.

## Flow
```
data/input/*.csv -> extract -> validate -> transform -> load (SQLite) -> archive
                                   |
                                   +-> bad rows -> data/output/rejected/
```

## Features
- Config-driven (`config.yaml`): paths, schema, retry, schedule
- Schema validation with row-level rejects (nothing silently dropped)
- Retry with exponential backoff on the load step
- Idempotent loads (re-running a file does not duplicate rows)
- Optional scheduler loop for continuous automation
- Logging to console and `logs/pipeline.log`
- Unit tests

## Run
```bash
pip install -r requirements.txt
python main.py                # run once on data/input
python main.py --schedule     # keep checking every interval
pytest                        # run tests
```

## Check the result
```bash
sqlite3 data/output/warehouse.db "select * from sales_clean;"
```

## Structure
```
main.py            entry point / scheduler
config.yaml        settings
pipeline/          extract, validate, transform, load, retry, runner
tests/             pytest tests
data/input/        drop CSV files here (sample included)
```
