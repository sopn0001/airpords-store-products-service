import os
import urllib.parse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# POC approach: SQL username/password from App Service Configuration settings
# Example:
# SQL_SERVER="myserver.database.windows.net"
# SQL_DATABASE="ecommerce"
# SQL_USERNAME="sqladmin"
# SQL_PASSWORD="..."

# Load .env file (only works locally)
load_dotenv()

def build_connection_string() -> str:
    server = os.getenv("SQL_SERVER")
    database = os.getenv("SQL_DATABASE")
    username = os.getenv("SQL_USERNAME")
    password = os.getenv("SQL_PASSWORD")

    if not all([server, database, username, password]):
        raise RuntimeError("Missing SQL environment variables (SQL_SERVER/SQL_DATABASE/SQL_USERNAME/SQL_PASSWORD).")

    # ODBC Driver 18 is common on App Service Linux images; adjust if needed.
    odbc = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server=tcp:{server},1433;"
        f"Database={database};"
        f"Uid={username};"
        f"Pwd={password};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )

    # If SQLALCHEMY_ODBC is set directly, use it; otherwise build from individual vars.
    odbc_encoded = os.environ.get("SQLALCHEMY_ODBC") or urllib.parse.quote_plus(odbc)
    return "mssql+pyodbc:///?odbc_connect=" + odbc_encoded

conn_str = build_connection_string()
print("SQL connection string:", conn_str)  # Log the connection string (without secrets) for debugging

engine = create_engine(conn_str, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()