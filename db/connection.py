"""
db/connection.py - Reusable MongoDB Atlas connection module for SMSI.

Why this file exists:
1. Loads the secret MONGO_URI safely from ".env" using python-dotenv so
   passwords are never stored in source code.
2. Creates one reusable PyMongo MongoClient instance (connection pool) instead
   of opening a brand-new connection on every web request.
3. Configures explicit timeouts so the web app fails cleanly instead of hanging
   if the internet or MongoDB Atlas is unreachable.
4. Provides a ping test function and safe, human-readable error handling that
   never prints or exposes credentials.
"""

import os
import re
from pathlib import Path
from time import perf_counter
from typing import Any
from urllib.parse import urlsplit

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import (
    ConfigurationError,
    ConnectionFailure,
    InvalidURI,
    OperationFailure,
    PyMongoError,
    ServerSelectionTimeoutError,
)

# ------------------------------------------------------------------------------
# ENVIRONMENT & CONNECTION TIMEOUT CONSTANTS
# ------------------------------------------------------------------------------
# Absolute path to d:\SMSI\.env (one folder above the db/ directory).
ENV_FILE_PATH = Path(__file__).resolve().parent.parent / ".env"

# Default database name used if MONGO_URI does not specify one in its path.
DEFAULT_DB_NAME = "smsi_db"

# How long PyMongo waits to locate an available MongoDB Atlas server (5 seconds).
DEFAULT_SERVER_SELECTION_TIMEOUT_MS = 5000

# How long PyMongo waits to finish the initial TCP/TLS network handshake (5 seconds).
DEFAULT_CONNECT_TIMEOUT_MS = 5000

# How long PyMongo waits for a single database query/command response (10 seconds).
DEFAULT_SOCKET_TIMEOUT_MS = 10000

# Module-level cache storing our single reusable MongoClient instance.
# PyMongo's MongoClient is thread-safe and manages a pool of connections internally.
_mongo_client: MongoClient | None = None


def _sanitize_error_message(raw_message: str) -> str:
    """
    Mask any accidental MongoDB username/password credentials inside an error text.

    Example: converts "mongodb+srv://user:pass@host" to "mongodb+srv://***:***@",
    acting as a safeguard so secrets never appear in logs or API responses.
    """
    return re.sub(
        r"(mongodb(?:\+srv)?://)[^\s@]+@",
        r"\1***:***@",
        str(raw_message),
    )


def _load_mongo_uri() -> str:
    """
    Load MONGO_URI from .env or environment variables and validate it safely.

    Never returns, prints, or includes the URI inside any error message.
    """
    # Load variables from d:\SMSI\.env into os.environ if the .env file exists.
    load_dotenv(dotenv_path=ENV_FILE_PATH)

    mongo_uri = os.environ.get("MONGO_URI", "").strip()
    if not mongo_uri:
        raise ValueError(
            "MONGO_URI is missing. Add your MongoDB Atlas connection string to the local .env file."
        )

    # Guard against common unedited template placeholders from Atlas or .env.example.
    if "<username>" in mongo_uri or "<password>" in mongo_uri or "<db_password>" in mongo_uri:
        raise ValueError(
            "MONGO_URI still contains placeholder text (<username> or <password>). "
            "Update .env with your real MongoDB Atlas database user credentials."
        )

    # Catch the common Atlas mistake of leaving '<' and '>' brackets around a real password.
    parsed_uri = urlsplit(mongo_uri)
    password = parsed_uri.password or ""
    if password.startswith("<") and password.endswith(">"):
        raise ValueError(
            "MONGO_URI password is still wrapped in '<' and '>' brackets. "
            "Remove the angle brackets around your password in .env."
        )

    return mongo_uri


def get_mongo_client(force_new: bool = False) -> MongoClient:
    """
    Return a reusable PyMongo MongoClient connected to MongoDB Atlas.

    Parameters:
    - force_new (bool): When True, closes any cached client and creates a fresh one.
    """
    global _mongo_client

    # Return the existing client if one is already initialized and reuse is desired.
    if _mongo_client is not None and not force_new:
        return _mongo_client

    # If replacing an existing client, close it cleanly first to free sockets.
    if force_new and _mongo_client is not None:
        close_mongo_client()

    mongo_uri = _load_mongo_uri()

    try:
        # Create the MongoClient with explicit timeouts and UTC timezone awareness.
        # tz_aware=True ensures datetimes returned by MongoDB include UTC timezone info.
        client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=DEFAULT_SERVER_SELECTION_TIMEOUT_MS,
            connectTimeoutMS=DEFAULT_CONNECT_TIMEOUT_MS,
            socketTimeoutMS=DEFAULT_SOCKET_TIMEOUT_MS,
            tz_aware=True,
        )
    except (InvalidURI, ConfigurationError) as exc:
        raise ConfigurationError(
            "Invalid MONGO_URI format. Check your .env connection string and ensure dnspython is installed. "
            f"Details: {_sanitize_error_message(str(exc))}"
        ) from exc

    _mongo_client = client
    return _mongo_client


def get_database(db_name: str | None = None) -> Database:
    """
    Return a PyMongo Database handle (defaults to the database in MONGO_URI or 'smsi_db').

    Note: Accessing a Database object in PyMongo is lightweight and lazy;
    no network call occurs until a command or query (like ping) is executed.
    """
    client = get_mongo_client()

    # Priority 1: Explicit function argument (useful for isolated tests later).
    if db_name:
        return client[db_name]

    # Priority 2: Optional MONGO_DB_NAME override in .env.
    env_db_name = os.environ.get("MONGO_DB_NAME", "").strip()
    if env_db_name:
        return client[env_db_name]

    # Priority 3: Database name embedded in MONGO_URI, falling back to DEFAULT_DB_NAME.
    return client.get_default_database(default=DEFAULT_DB_NAME)


def close_mongo_client() -> None:
    """
    Close the cached MongoClient connection pool and reset the module cache.
    """
    global _mongo_client

    if _mongo_client is not None:
        _mongo_client.close()
        _mongo_client = None


def test_database_connection() -> dict[str, Any]:
    """
    Verify live connectivity to MongoDB Atlas by sending an admin 'ping' command.

    Returns a dictionary safe for API responses and terminal output—never
    including MONGO_URI, usernames, or passwords.
    """
    start_time = perf_counter()

    try:
        client = get_mongo_client()
        database = get_database()

        # The 'ping' command tests both network reachability and authentication.
        ping_response = client.admin.command("ping")
        latency_ms = round((perf_counter() - start_time) * 1000, 2)

        ping_ok = ping_response.get("ok") == 1
        return {
            "connected": ping_ok,
            "ping_ok": ping_ok,
            "database": database.name,
            "latency_ms": latency_ms,
            "message": "Successfully connected to MongoDB Atlas and verified ping.",
        }

    except ValueError as exc:
        return {
            "connected": False,
            "ping_ok": False,
            "database": None,
            "latency_ms": None,
            "message": str(exc),
        }
    except OperationFailure:
        # Reset cached client so a corrected password in .env can be retried cleanly.
        close_mongo_client()
        return {
            "connected": False,
            "ping_ok": False,
            "database": None,
            "latency_ms": None,
            "message": (
                "MongoDB Atlas authentication failed. Verify your database username, "
                "password (remove any < > brackets and avoid or URL-encode special characters), "
                "and permissions in Atlas Database Access."
            ),
        }
    except ServerSelectionTimeoutError:
        close_mongo_client()
        return {
            "connected": False,
            "ping_ok": False,
            "database": None,
            "latency_ms": None,
            "message": (
                "Could not reach MongoDB Atlas within the server selection timeout (5s). "
                "Check your internet connection and verify your IP address is allowed in Atlas Network Access."
            ),
        }
    except (ConfigurationError, InvalidURI) as exc:
        close_mongo_client()
        return {
            "connected": False,
            "ping_ok": False,
            "database": None,
            "latency_ms": None,
            "message": _sanitize_error_message(str(exc)),
        }
    except (ConnectionFailure, PyMongoError) as exc:
        close_mongo_client()
        return {
            "connected": False,
            "ping_ok": False,
            "database": None,
            "latency_ms": None,
            "message": f"MongoDB connection error: {_sanitize_error_message(str(exc))}",
        }


if __name__ == "__main__":
    # Allow running "python -m db.connection" directly in the terminal to verify
    # Atlas connectivity without revealing any secret connection strings.
    result = test_database_connection()
    print("SMSI MongoDB Atlas Connection Check")
    print("-----------------------------------")
    print(f"Connected : {result['connected']}")
    print(f"Ping OK   : {result['ping_ok']}")
    print(f"Database  : {result['database']}")
    print(f"Latency   : {result['latency_ms']} ms")
    print(f"Message   : {result['message']}")
    close_mongo_client()
