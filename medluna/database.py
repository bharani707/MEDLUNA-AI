from sqlalchemy import create_engine, String, Integer, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase): pass
class Document(Base):
    __tablename__="documents"
    id: Mapped[str]=mapped_column(String(36),primary_key=True)
    created_at: Mapped[str]=mapped_column(String(40))
    status: Mapped[str]=mapped_column(String(40))
    size_bytes: Mapped[int]=mapped_column(Integer)

def serialize(row):
    return {k:getattr(row,k) for k in ("id","created_at","status","size_bytes")}

class Repository:
    def __init__(self,url):
        self.engine=create_engine(url)
    def initialize(self):
        Base.metadata.create_all(self.engine)
    def add(self,**values):
        with Session(self.engine) as s:
            s.add(Document(**values)); s.commit()
    def list(self,limit,offset,status=None):
        q=select(Document)
        if status: q=q.where(Document.status==status)
        with Session(self.engine) as s:
            return [serialize(x) for x in s.scalars(q.order_by(Document.created_at.desc(),Document.id).offset(offset).limit(limit))]
    def get(self,ident):
        with Session(self.engine) as s:
            row=s.get(Document,ident)
            return serialize(row) if row else None
    def delete(self,ident):
        with Session(self.engine) as s:
            row=s.get(Document,ident)
            if not row:return False
            s.delete(row);s.commit();return True
