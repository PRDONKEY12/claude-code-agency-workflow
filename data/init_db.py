"""Create empty local SQLite databases from schema.sql (idempotent)."""
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
SCHEMA = (HERE / 'schema.sql').read_text(encoding='utf-8')

def initialize(directory=HERE):
    directory = Path(directory)
    for name in ('contacts', 'ideas', 'posts'):
        path = directory / f'{name}.db'
        conn = sqlite3.connect(path)
        try:
            with conn:
                conn.executescript(SCHEMA)
        finally:
            conn.close()
    return [directory / f'{name}.db' for name in ('contacts', 'ideas', 'posts')]

if __name__ == '__main__':
    for db in initialize():
        print(db)
