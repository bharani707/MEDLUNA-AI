from alembic import op
import sqlalchemy as sa
revision="0002_security"
down_revision="0001_documents"
branch_labels=None
depends_on=None
def upgrade():
    op.add_column("documents",sa.Column("owner",sa.String(128),nullable=False,server_default="local"))
    op.create_table("users",sa.Column("id",sa.String(128),primary_key=True),sa.Column("password_hash",sa.String(512),nullable=False),sa.Column("role",sa.String(16),nullable=False))
    op.create_table("security_events",sa.Column("id",sa.String(36),primary_key=True),sa.Column("created_at",sa.String(40),nullable=False),sa.Column("ciphertext",sa.String(4096),nullable=False))
def downgrade():
    op.drop_table("security_events")
    op.drop_table("users")
    op.drop_column("documents","owner")
