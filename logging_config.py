import logging
import os
from datetime import datetime, timedelta

def clear_old_logs(log_dir="logs", retention_days=3):
    os.makedirs(log_dir, exist_ok=True)

    for file_name in os.listdir(log_dir):
        file_path = os.path.join(log_dir, file_name)

        if not os.path.isfile(file_path):
            continue
        if not file_name.endswith(".log"):
            continue

        date_string = os.path.splitext(file_name)[0]

        try:
            file_date = datetime.strptime(date_string, "%Y-%m-%d")
        except ValueError:
            continue

        if datetime.now() - file_date > timedelta(days=retention_days):
            os.remove(file_path)


def setup_logging(log_dir="logs"):
    os.makedirs(log_dir, exist_ok=True)

    log_name = datetime.now().strftime(
        os.path.join(log_dir, "%Y-%m-%d.log")
    )

    logging.basicConfig(
        filename=log_name,
        level=logging.INFO,
        format=(
            "%(asctime)s | %(filename)s:%(lineno)d | %(levelname)s | %(message)s")
    )