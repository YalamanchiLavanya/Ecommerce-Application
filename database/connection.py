
import mysql.connector
import os
from urllib.parse import urlparse, unquote

def DatabaseConnection():
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        parsed = urlparse(database_url)

        return mysql.connector.connect(
            host=parsed.hostname,
            port=parsed.port or 3306,
            user=unquote(parsed.username or ""),
            password=unquote(parsed.password or ""),
            database=parsed.path.lstrip("/"),
            ssl_disabled=False
        )

    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"]
    )
