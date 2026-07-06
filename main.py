from dotenv import load_dotenv
from api_client import get_statistics
from parser import parse_data
from db import create_table, save_statistics, get_aggregated_statistics
from google_sheets import upload_data_to_G_sheets
from datetime import datetime, timedelta
from email_sender import send_email
import logging
import os
from logging_config import clear_old_logs, setup_logging


load_dotenv()

def get_date_range():
    env_start_date = os.getenv("START_DATE")
    env_end_date = os.getenv("END_DATE")

    if env_start_date and env_end_date:
        return env_start_date, env_end_date

    yesterday = datetime.now() - timedelta(days=1)

    start_date = yesterday.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    ).strftime("%Y-%m-%d %H:%M:%S.%f")

    end_date = yesterday.replace(
        hour=23,
        minute=59,
        second=59,
        microsecond=999999
    ).strftime("%Y-%m-%d %H:%M:%S.%f")
    return start_date, end_date

def main():
    start_time = datetime.now()
    try:
        start_date, end_date = get_date_range()
        logging.info(f"Date range: {start_date} - {end_date}")
        logging.info("Creating a table if not exists")
        create_table()

        logging.info("Obtaining data from API")
        raw_data = get_statistics(start_date, end_date)

        if not raw_data:
            logging.warning("No data received from API")
            return

        logging.info(f"Records received from API: {len(raw_data)}")

        logging.info("Parsing data")
        parsed_data, parsing_stats = parse_data(raw_data)

        logging.info(f"Parsing stats: {parsing_stats}")

        if not parsed_data:
            logging.warning("No valid records after parsing")
            return

        logging.info(
            "Example of parsed data: user_id=%s, is_correct=%s, "
            "attempt_type=%s, created_at=%s",
            parsed_data[0]["user_id"],
            parsed_data[0]["is_correct"],
            parsed_data[0]["attempt_type"],
            parsed_data[0]["created_at"]
        )

        logging.info(f"Records after parsing: {len(parsed_data)}")

        logging.info("Saving data in DB")
        save_statistics(parsed_data)
        logging.info("Data has been saved in DB")

        logging.info("Aggregating daily statistics from DB")
        daily_agg_results = get_aggregated_statistics(start_date, end_date)

        if not daily_agg_results:
            logging.warning("No aggregated data to upload to Google Sheets")
            return

        logging.info(f"Aggregated rows: {len(daily_agg_results)}")
        logging.info(f"Data ready for Google Sheets: {daily_agg_results}")

        logging.info("Uploading aggregated statistics to Google Sheets")
        upload_data_to_G_sheets(daily_agg_results)
        logging.info("Aggregated statistics uploaded to Google Sheets")

        logging.info("Sending email notification")

        try:
            total_attempts = sum(
                row["total_attempts"] for row in daily_agg_results
            )
            total_run_attempts = sum(
                row["run_attempts"] for row in daily_agg_results
            )
            total_submit_attempts = sum(
                row["submit_attempts"] for row in daily_agg_results
            )
            total_successful_submit_attempts = sum(
                row["successful_submit_attempts"]
                for row in daily_agg_results
            )

            dates = ", ".join(
                row["date"] for row in daily_agg_results
            )

            send_email(
                subject="Daily aggregation data",
                message=(
                    "Script successfully completed.\n\n"
                    f"Requested period: {start_date} - {end_date}\n"
                    f"Aggregated dates: {dates}\n\n"
                    f"Rows uploaded to Google Sheets: {len(daily_agg_results)}\n"
                    f"Total attempts: {total_attempts}\n"
                    f"Run attempts: {total_run_attempts}\n"
                    f"Submit attempts: {total_submit_attempts}\n"
                    f"Successful submit attempts: "
                    f"{total_successful_submit_attempts}\n"
                )
            )

            logging.info("Email notification sent successfully")

        except Exception as err:
            logging.error(
                f"Failed to send email notification: {err}",
                exc_info=True
            )

    except Exception as err:
        logging.error(f"Error: {err}", exc_info=True)

    finally:
        end_time = datetime.now()
        logging.info(f"Total execution time: {end_time - start_time}")


if __name__ == "__main__":
    clear_old_logs()
    setup_logging()
    main()