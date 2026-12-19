# ADR 0001 PostgreSQL and existing records

**Status** Accepted for Phase 1.

Use PostgreSQL as the default database with Django 5.2 LTS and Psycopg. Keep existing auth user IDs and legacy model names through the first cutover. Export a read-only SQLite snapshot through Django and load it into a freshly migrated PostgreSQL database. Regenerate permission metadata, retain account and activity data, and require a new session after transfer.

Keeping the first migration about storage makes row counts and historical activity easier to verify. Future migrations can normalize learning and rewards with explicit provenance for historical values. Use a modular Django monolith, with separate domain applications introduced alongside their workflows. Defer Redis and Celery until features demonstrate a need for shared caching or asynchronous work.
