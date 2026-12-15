from alembic import op


revision = "0001"
down_revision = None


def upgrade():
    op.create_check_constraint("ck_users_balance_nonnegative", "users", "balance >= 0")


def downgrade():
    op.drop_constraint("ck_users_balance_nonnegative", "users", type_="check")
