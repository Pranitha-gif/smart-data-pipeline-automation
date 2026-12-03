"""Entry point for Smart Data Pipeline Automation.

Usage:
    python main.py                 # run once
    python main.py --schedule      # run repeatedly using config interval
    python main.py --config my.yaml
"""
import argparse
import time

from pipeline.logger import get_logger
from pipeline.runner import load_config, run_once

log = get_logger()


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Data Pipeline Automation")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--schedule", action="store_true", help="run on an interval")
    args = parser.parse_args()

    cfg = load_config(args.config)
    scheduled = args.schedule or cfg["schedule"]["enabled"]

    if not scheduled:
        run_once(cfg)
        return

    interval = cfg["schedule"]["interval_seconds"]
    log.info("Scheduler started; checking every %ds (Ctrl+C to stop)", interval)
    try:
        while True:
            run_once(cfg)
            time.sleep(interval)
    except KeyboardInterrupt:
        log.info("Scheduler stopped")


if __name__ == "__main__":
    main()
