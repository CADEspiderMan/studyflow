import logging

def setup_logging():
    logging.basicConfig(
        level = logging.INFO,
        format = "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        #       2026-12-02 20:00:00 | INFO | app.main | StudyFlow started
    )