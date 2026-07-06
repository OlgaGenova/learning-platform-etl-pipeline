# Learning Platform Analytics Pipeline

ETL pipeline for collecting LMS activity data from an API, storing it in PostgreSQL, aggregating daily metrics, exporting the results to Google Sheets, and sending an email notification after a successful run.

The project demonstrates an end-to-end analytics pipeline: API extraction, data parsing, PostgreSQL loading, duplicate handling, daily aggregation, reporting, logging, and scheduled execution with cron.

## Pipeline overview

The pipeline performs the following steps:

1. Gets activity data from an API for a selected date range.
2. Parses nested fields from the raw API response.
3. Saves structured records into PostgreSQL.
4. Avoids duplicate inserts using a database uniqueness constraint.
5. Aggregates daily metrics from PostgreSQL.
6. Uploads the aggregated results to Google Sheets.
7. Sends an email notification with a short summary of the run.
8. Writes execution logs and removes old log files.
9. Can be scheduled to run automatically every morning with cron.

## Data flow

```text
API
  -> Python parser
  -> PostgreSQL
  -> Daily aggregation
  -> Google Sheets
  -> Email notification
  -> Local logs
```

## Tech stack

* Python
* PostgreSQL
* Google Sheets API
* SMTP email notifications
* cron

## Installation

Clone the repository and go to the project folder:

```bash
git clone https://github.com/OlgaGenova/learning-platform-etl-pipeline.git
cd learning-platform-etl-pipeline
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create a local `.env` file based on `.env.template`:

```bash
cp .env.template .env
```

Then fill in the required API, PostgreSQL, Google Sheets, and email credentials in `.env`.

The `.env` file contains sensitive credentials and must not be committed to GitHub.

## Date range logic

The pipeline supports two modes.

### 1. Manual date range

If `START_DATE` and `END_DATE` are specified in `.env`, the script uses them:

```env
START_DATE=2026-07-03 00:00:00.000000
END_DATE=2026-07-03 23:59:59.999999
```

This mode is useful for testing or reloading data for a specific period.

### 2. Automatic daily mode

If `START_DATE` and `END_DATE` are empty, the script automatically loads data for the previous calendar day.

This mode is intended for daily scheduled execution with cron.

## PostgreSQL setup

Create a PostgreSQL database and add its connection parameters to `.env`.

The `statistics` table is created automatically when the script runs.

Duplicate records are skipped using the uniqueness constraint on:

```text
user_id, lis_result_sourcedid, attempt_type, created_at
```

## Google Sheets setup

The project writes aggregated daily statistics to the first worksheet of a Google Sheets file.

Before running the script, prepare Google Sheets access:

1. Create a Google Cloud project.
2. Enable Google Sheets API and Google Drive API.
3. Create a service account.
4. Generate a JSON key for the service account.
5. Save the JSON file locally, for example:

```text
credentials/google_credentials.json
```

6. Create a Google Sheets file.
7. Share this Google Sheets file with the service account email address.
8. Give the service account Editor access.
9. Add the Google Sheets file name and credentials path to `.env`.

The script uses the first worksheet of the spreadsheet.

If the first row is empty, the script adds headers automatically:

```text
date, total_attempts, run_attempts, submit_attempts, successful_submit_attempts, unique_users
```

If a date already exists in column A, the script updates that row. If the date is new, the script appends a new row.

## Email notification setup

The project sends an email notification after the aggregated data has been uploaded to Google Sheets.

To enable email notifications, add SMTP settings to `.env` using `.env.template` as a reference.

For Gmail, use an app password or SMTP password instead of the regular account password.

The email includes:

* requested date range;
* aggregated dates;
* number of uploaded rows;
* total attempts;
* run attempts;
* submit attempts;
* successful submit attempts.

## Logging

Logs are written to the `logs/` directory.

The log file name is based on the current date:

```text
logs/YYYY-MM-DD.log
```

Old log files are removed automatically according to the retention period set in `logging_config.py`.

## Running the pipeline manually

Activate the virtual environment and run:

```bash
python main.py
```

## Scheduled execution with cron

The pipeline can be scheduled to run automatically every morning with cron.

Open the crontab editor:

```bash
crontab -e
```

Example cron entry:

```cron
SHELL=/bin/bash
TZ=Europe/Sofia

0 7 * * * cd /path/to/learning-platform-etl-pipeline && /path/to/learning-platform-etl-pipeline/venv/bin/python main.py
```

This example runs the pipeline every day at 07:00.

The script writes its own logs to the `logs/` directory, so a separate `cron.log` file is not required.


## Notes

Raw API data is transformed before being inserted into PostgreSQL.

Daily aggregation is calculated from PostgreSQL, not directly from the API response.

Google Sheets is used as a lightweight reporting layer.

Email notification is sent after the Google Sheets upload step.

Logs are stored locally and old log files are removed automatically.

## Security notes

The following files should not be committed to GitHub:

```text
.env
credentials/*.json
logs/*.log
