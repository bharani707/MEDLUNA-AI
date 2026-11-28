from alembic import op
import sqlalchemy as sa
revision="0001_documents"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("documents",sa.Column("id",sa.String(36),primary_key=True),sa.Column("created_at",sa.String(40),nullable=False),sa.Column("status",sa.String(40),nullable=False),sa.Column("size_bytes",sa.Integer(),nullable=False))
def downgrade():
    op.drop_table("documents")
