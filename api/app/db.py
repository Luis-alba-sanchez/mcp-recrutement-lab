from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from .config import Config


@contextmanager
def get_db_connection():
    conn = psycopg.connect(Config.database_dsn(), row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
