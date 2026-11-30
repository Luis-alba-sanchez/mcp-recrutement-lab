import os


class Config:
    DB_NAME = os.getenv("POSTGRES_DB", "mcp_recrutement_db")
    DB_USER = os.getenv("POSTGRES_USER", "luislegend")
    DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "sdf")
    DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
    DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
    FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))

    @classmethod
    def database_dsn(cls) -> str:
        return (
            f"dbname={cls.DB_NAME} "
            f"user={cls.DB_USER} "
            f"password={cls.DB_PASSWORD} "
            f"host={cls.DB_HOST} "
            f"port={cls.DB_PORT}"
        )