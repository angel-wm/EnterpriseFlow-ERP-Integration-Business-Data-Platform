from psycopg.types.json import Jsonb

from odoo_api import cursor_of

DDL = """
CREATE SCHEMA IF NOT EXISTS raw;
CREATE TABLE IF NOT EXISTS raw.odoo_record (
    source text NOT NULL,
    model text NOT NULL,
    source_id bigint NOT NULL,
    source_write_date timestamp NOT NULL,
    payload jsonb NOT NULL,
    missing_at timestamptz,
    PRIMARY KEY (source, model, source_id)
);
CREATE TABLE IF NOT EXISTS raw.odoo_checkpoint (
    source text NOT NULL,
    model text NOT NULL,
    write_date timestamp NOT NULL,
    source_id bigint NOT NULL,
    PRIMARY KEY (source, model)
);
"""

UPSERT = """
INSERT INTO raw.odoo_record AS target (source, model, source_id, source_write_date, payload)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (source, model, source_id) DO UPDATE
SET source_write_date = EXCLUDED.source_write_date, payload = EXCLUDED.payload, missing_at = NULL
WHERE EXCLUDED.source_write_date >= target.source_write_date
AND (target.source_write_date, target.payload, target.missing_at)
    IS DISTINCT FROM (EXCLUDED.source_write_date, EXCLUDED.payload, NULL)
"""


class Landing:
    def __init__(self, conn, source):
        self.conn = conn
        self.source = source
        acquired, = conn.execute("SELECT pg_try_advisory_lock(hashtextextended(%s, 0))", (source,)).fetchone()
        if not acquired:
            raise RuntimeError("An ingestion run already holds the source lock.")
        with conn.transaction():
            conn.execute(DDL)

    def checkpoint(self, model):
        return self.conn.execute(
            "SELECT write_date, source_id FROM raw.odoo_checkpoint WHERE source = %s AND model = %s",
            (self.source, model),
        ).fetchone()

    def load(self, model, rows, checkpoint, *, fail=False):
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.executemany(UPSERT, [
                (self.source, model, row["id"], cursor_of(row)[0], Jsonb(row)) for row in rows
            ])
            changed = cur.rowcount
            if fail:
                raise RuntimeError("Injected failure before page checkpoint commit.")
            cur.execute("""
                INSERT INTO raw.odoo_checkpoint AS saved (source, model, write_date, source_id)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (source, model) DO UPDATE
                SET write_date = EXCLUDED.write_date, source_id = EXCLUDED.source_id
                WHERE (EXCLUDED.write_date, EXCLUDED.source_id) > (saved.write_date, saved.source_id)
                """, (self.source, model, *checkpoint))
        return changed

    def mark_missing(self, model, ids):
        return self.conn.execute("""
            UPDATE raw.odoo_record SET missing_at = now()
            WHERE source = %s AND model = %s AND missing_at IS NULL
            AND source_id <> ALL(%s::bigint[])
            """, (self.source, model, ids)).rowcount

    def present(self, model, cutoff):
        return dict(self.conn.execute("""
            SELECT source_id, payload FROM raw.odoo_record
            WHERE source = %s AND model = %s AND source_write_date < %s AND missing_at IS NULL
            """, (self.source, model, cutoff)))
