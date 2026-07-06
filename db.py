import os
import psycopg2
from psycopg2.extras import execute_values
import logging
from dotenv import load_dotenv
load_dotenv()


def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )


def create_table():
    conn=None
    cursor=None

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id SERIAL PRIMARY KEY,
                user_id TEXT,
                oauth_consumer_key TEXT,
                lis_result_sourcedid TEXT,
                lis_outcome_service_url TEXT,
                is_correct INTEGER CHECK (is_correct IN (0, 1) OR is_correct IS NULL),
                attempt_type TEXT,
                created_at TIMESTAMP,
                UNIQUE (user_id, lis_result_sourcedid, attempt_type, created_at)
            );
        """)
        conn.commit()
        logging.info("Table ready.")
    except Exception:
        logging.exception("Error creating table")
        raise
                      
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def save_statistics(records):
    if not records:
        logging.info("No records to insert.")
        return
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM statistics;")
        before_count = cursor.fetchone()[0]
        logging.info(f"Records before insert: {before_count}")

        insert_query = """
            INSERT INTO statistics (
                user_id,
                oauth_consumer_key,
                lis_result_sourcedid,
                lis_outcome_service_url,
                is_correct,
                attempt_type,
                created_at
            )
            VALUES %s
            ON CONFLICT (user_id, lis_result_sourcedid, attempt_type, created_at)
            DO NOTHING
        """

        values = []
        for record in records:
            record_tuple = (
                record["user_id"],
                record["oauth_consumer_key"],
                record["lis_result_sourcedid"],
                record["lis_outcome_service_url"],
                record["is_correct"],
                record["attempt_type"],
                record["created_at"],
            )
            values.append(record_tuple)

        logging.info(f'Attempting to insert {len(values)} records')
        execute_values(cursor, insert_query, values)
        cursor.execute("SELECT COUNT(*) FROM statistics;")
        after_count = cursor.fetchone()[0]
        inserted = after_count - before_count
        logging.info(f'Inserted new records: {inserted}')
        logging.info(f"Duplicates skipped: {len(values) - inserted}")
        logging.info(f'Total records in DB: {after_count}')
        conn.commit()

    except Exception as err:
        logging.error(f'Error updating table: {err}', exc_info=True)
        raise
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def get_aggregated_statistics(start_date, end_date):
    conn = None
    cursor = None

    try:
        logging.info("Getting daily aggregated statistics")

        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT
                created_at::date AS date,
                COUNT(*) AS total_attempts,
                COUNT(*) FILTER (WHERE attempt_type = 'run') AS run_attempts,
                COUNT(*) FILTER (WHERE attempt_type = 'submit') AS submit_attempts,
                COUNT(*) FILTER (
                    WHERE attempt_type = 'submit' AND is_correct = 1
                ) AS successful_submit_attempts,
                COUNT(DISTINCT user_id) AS unique_users
            FROM statistics
            WHERE created_at >= %s
              AND created_at <= %s
            GROUP BY created_at::date
            ORDER BY created_at::date;
        """

        cursor.execute(query, (start_date, end_date))
        rows = cursor.fetchall()

        result = []

        for row in rows:
            result.append({
                "date": row[0].isoformat(),
                "total_attempts": row[1],
                "run_attempts": row[2],
                "submit_attempts": row[3],
                "successful_submit_attempts": row[4],
                "unique_users": row[5]
            })

        logging.info(f"Daily aggregated statistics: {result}")

        return result

    except Exception as err:
        logging.error(
            f"Error getting aggregated statistics: {err}",
            exc_info=True
        )
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
        
