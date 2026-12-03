import logging
from pathlib import Path


def get_logger(name: str = "pipeline") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    Path("logs").mkdir(exist_ok=True)
    for h in (logging.StreamHandler(), logging.FileHandler("logs/pipeline.log")):
        h.setFormatter(fmt)
        logger.addHandler(h)
    return logger
