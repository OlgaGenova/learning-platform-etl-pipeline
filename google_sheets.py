import os
import logging
from dotenv import load_dotenv
import gspread
from google.oauth2.service_account import Credentials

load_dotenv()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]


def upload_data_to_G_sheets(list_agg_results):
    try:
        logging.info("Uploading data to Google Sheets")

        creds = Credentials.from_service_account_file(
            os.getenv("GOOGLE_CREDENTIALS_FILE"),
            scopes=SCOPES
        )

        client = gspread.authorize(creds)

        spreadsheet = client.open(os.getenv("GOOGLE_SHEET_NAME"))
        worksheet = spreadsheet.sheet1

        headers = [
            "date",
            "total_attempts",
            "run_attempts",
            "submit_attempts",
            "successful_submit_attempts",
            "unique_users"
        ]

        existing_headers = worksheet.row_values(1)

        if not existing_headers:
            worksheet.update("A1:F1", [headers])
            logging.info("Headers added to Google Sheets")

        existing_dates = worksheet.col_values(1)[1:]

        existing_date_rows = {}

        for index, date_value in enumerate(existing_dates, start=2):
            if date_value:
                existing_date_rows[date_value] = index

        rows_to_append = []
        updated_rows_count = 0

        for dict_agg_results in list_agg_results:
            row = [
                dict_agg_results["date"],
                dict_agg_results["total_attempts"],
                dict_agg_results["run_attempts"],
                dict_agg_results["submit_attempts"],
                dict_agg_results["successful_submit_attempts"],
                dict_agg_results["unique_users"]
            ]

            date = dict_agg_results["date"]

            if date in existing_date_rows:
                row_number = existing_date_rows[date]
                worksheet.update(f"A{row_number}:F{row_number}", [row])
                updated_rows_count += 1

            else:
                rows_to_append.append(row)

        if rows_to_append:
            worksheet.append_rows(
                rows_to_append,
                value_input_option="USER_ENTERED"
            )

        logging.info(
            "Google Sheets upload completed. "
            f"Updated rows: {updated_rows_count}. "
            f"Appended rows: {len(rows_to_append)}."
        )

    except Exception as err:
        logging.error(f"Google Sheets upload error: {err}", exc_info=True)
        raise