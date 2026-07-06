import requests
import logging
import os

API_URL = "https://b2b.itresume.ru/api/statistics"

def get_statistics(start_date, end_date):
    params = {
        "client": os.getenv("API_CLIENT"),
        "client_key": os.getenv("API_CLIENT_KEY"),
        "start": start_date,
        "end": end_date
}

    try:
        response = requests.get(API_URL, params=params, timeout=70)
        response.raise_for_status()
        logging.info('API request successful')

    except requests.exceptions.RequestException as err:
        logging.error(f'connection error: {err}', exc_info=True)
        raise

    return response.json()


