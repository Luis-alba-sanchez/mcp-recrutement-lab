import os


class Config:
    DB_NAME = os.getenv("POSTGRES_DB", "mcp_recrutement_db")
    DB_USER = os.getenv("POSTGRES_USER", "luislegend")
    DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "sdf")
    DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
    DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))

    @classmethod
    def database_dsn(cls) -> str:
        return (
            f"dbname={cls.DB_NAME} user={cls.DB_USER} password={cls.DB_PASSWORD} host={cls.DB_HOST} port={cls.DB_PORT}"
        )
