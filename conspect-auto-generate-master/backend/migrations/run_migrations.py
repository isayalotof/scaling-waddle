#!/usr/bin/env python3
"""Database migration runner."""

import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import psycopg2
from app.config import get_settings


class MigrationRunner:
    """Database migration runner."""

    def __init__(self, connection_string: str, migrations_dir: str):
        """
        Initialize migration runner.

        Args:
            connection_string: PostgreSQL connection string
            migrations_dir: Directory containing migration files
        """
        self._connection_string = connection_string
        self._migrations_dir = Path(migrations_dir)

    def run_migrations(self) -> None:
        """Run all SQL migration files in order."""
        migration_files = sorted(
            [f for f in self._migrations_dir.glob("*.sql")]
        )

        if not migration_files:
            print("No migration files found.")
            return

        conn = psycopg2.connect(self._connection_string)
        cursor = conn.cursor()

        try:
            for migration_file in migration_files:
                print(f"Running migration: {migration_file.name}")
                
                with open(migration_file, 'r', encoding='utf-8') as f:
                    sql = f.read()
                
                cursor.execute(sql)
                conn.commit()
                print(f"✓ Completed: {migration_file.name}")

            print("\n✅ All migrations completed successfully!")

        except Exception as e:
            conn.rollback()
            print(f"\n❌ Migration failed: {str(e)}")
            raise

        finally:
            cursor.close()
            conn.close()


def main():
    """Main entry point."""
    settings = get_settings()
    migrations_dir = Path(__file__).parent

    print("🔄 Starting database migrations...\n")
    
    runner = MigrationRunner(
        connection_string=settings.database_url,
        migrations_dir=str(migrations_dir)
    )
    
    runner.run_migrations()


if __name__ == "__main__":
    main()

