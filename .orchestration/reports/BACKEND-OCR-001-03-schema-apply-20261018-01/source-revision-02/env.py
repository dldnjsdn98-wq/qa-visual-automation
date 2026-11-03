"""Dedicated online environment; never imports original env, app, engine or models."""
from alembic import context

cfg = context.config
connection = cfg.attributes.get("connection")
transaction = cfg.attributes.get("owned_transaction")
token = cfg.attributes.get("guard_token")
if context.is_offline_mode() or connection is None or transaction is None or token is None:
    raise RuntimeError("EXPLICIT_GUARDED_CONNECTION_REQUIRED")
if (cfg.attributes.get("guard_passed") is not True
        or connection.info.get("schema_apply_guard") is not token
        or connection.get_transaction() is not transaction or not transaction.is_active
        or not connection.in_transaction() or connection.closed or connection.invalidated
        or connection.dialect.name != "postgresql" or connection.dialect.driver != "psycopg"
        or connection.dialect.default_schema_name != "public"):
    raise RuntimeError("OWNED_TRANSACTION_REQUIRED")

target_metadata = None
context.configure(
    connection=connection, target_metadata=target_metadata,
    version_table="alembic_version", version_table_schema="public",
    transactional_ddl=True, transaction_per_migration=False,
)
# Alembic's installed implementation returns nullcontext for an external transaction.
# This environment never commits/rolls back/closes or creates a connection.
with context.begin_transaction():
    context.run_migrations()
if connection.get_transaction() is not transaction or not transaction.is_active:
    raise RuntimeError("OWNED_TRANSACTION_LOST")
