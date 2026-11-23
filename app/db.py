"""Tiny MySQL helpers: open a connection, run a query, get rows back as dicts.

We write SQL by hand (no ORM) so every query can be read and explained.
Always pass values as `params`, never paste them into the SQL string:
the connector then escapes them safely (this prevents SQL injection).
"""
import mysql.connector

from app import config


def connect(use_database=True):
    """Open a new MySQL connection using the settings from .env."""
    settings = {
        "host": config.DB_HOST,
        "port": config.DB_PORT,
        "user": config.DB_USER,
        "password": config.DB_PASSWORD,
        "charset": "utf8mb4",   # full Unicode: ₹ signs, Hindi and Hinglish text
    }
    if use_database:
        settings["database"] = config.DB_NAME
    return mysql.connector.connect(**settings)


def query(sql, params=()):
    """Run a SELECT and return a list of rows, each row a dict {column: value}."""
    connection = connect()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        connection.close()


def execute(sql, params=()):
    """Run an INSERT / UPDATE / DELETE, commit it, and return the new row id (if any)."""
    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute(sql, params)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()
