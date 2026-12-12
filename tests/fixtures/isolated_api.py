"""Run the real API against a schema owned exclusively by one Playwright test."""
import os
import signal
import socket
import sys
import threading
from pathlib import Path
from uuid import uuid4

import psycopg
import uvicorn
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo


ROOT = Path(__file__).resolve().parents[2]
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://padx:padx_local_only@db:5432/padx"
)


def main():
    schema = f"padx_test_{uuid4().hex}"
    created = False

    def terminate(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, terminate)
    try:
        with psycopg.connect(DATABASE_URL) as connection:
            if not connection.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'btree_gist')"
            ).fetchone()[0]:
                raise RuntimeError("Apply the Scheduling migrations before running booking tests")
            connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
            created = True
            connection.execute(
                sql.SQL("SET LOCAL search_path TO {}, public").format(sql.Identifier(schema))
            )
            for migration in ("001_bookings.sql", "002_duration_overlap.sql"):
                connection.execute((ROOT / "services/api/migrations" / migration).read_text())

        options = conninfo_to_dict(DATABASE_URL).get("options", os.environ.get("PGOPTIONS", ""))
        os.environ["DATABASE_URL"] = make_conninfo(
            DATABASE_URL, options=f"{options} -csearch_path={schema}".strip()
        )
        with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
            current_schema = connection.execute("SELECT current_schema()").fetchone()[0]
            if current_schema != schema:
                raise RuntimeError("The isolated API database schema was not selected")
        from services.api.main import app

        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))

            def stop_on_eof():
                sys.stdin.read()
                server.should_exit = True

            threading.Thread(target=stop_on_eof, daemon=True).start()
            print(f"PORT={listener.getsockname()[1]}", flush=True)
            server.run(sockets=[listener])
    finally:
        if created:
            with psycopg.connect(DATABASE_URL) as connection:
                connection.execute(
                    sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema))
                )


if __name__ == "__main__":
    main()
