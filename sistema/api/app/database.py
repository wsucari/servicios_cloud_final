"""Conexiones transaccionales; las escrituras se confirman al salir del contexto."""

import os

import psycopg
from psycopg.rows import dict_row


def database_connection():
    return psycopg.connect(
        host=os.environ["POSTGRES_HOST"],
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    )
