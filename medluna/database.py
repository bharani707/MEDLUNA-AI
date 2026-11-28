from sqlalchemy import create_engine, String, Integer, select, delete
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase): pass
class Document(Base):
    __tablename__="documents"
    id: Mapped[str]=mapped_column(String(36),primary_key=True)
    created_at: Mapped[str]=mapped_column(String(40))
    status: Mapped[str]=mapped_column(String(40))
    size_bytes: Mapped[int]=mapped_column(Integer)

    owner: Mapped[str]=mapped_column(String(128),default="local")
class User(Base):
    __tablename__="users"
    id: Mapped[str]=mapped_column(String(128),primary_key=True)
    password_hash: Mapped[str]=mapped_column(String(512))
    role: Mapped[str]=mapped_column(String(16))
class Audit(Base):
    __tablename__="security_events"
    id: Mapped[str]=mapped_column(String(36),primary_key=True)
    created_at: Mapped[str]=mapped_column(String(40))
    ciphertext: Mapped[str]=mapped_column(String(4096))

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
    def list(self,limit,offset,status=None,owner=None):
        q=select(Document)
        if owner is not None: q=q.where(Document.owner==owner)
        if status: q=q.where(Document.status==status)
        with Session(self.engine) as s:
            return [serialize(x) for x in s.scalars(q.order_by(Document.created_at.desc(),Document.id).offset(offset).limit(limit))]
    def get(self,ident,owner=None):
        with Session(self.engine) as s:
            row=s.get(Document,ident)
            return serialize(row) if row and (owner is None or row.owner==owner) else None
    def delete(self,ident,owner=None):
        with Session(self.engine) as s:
            row=s.get(Document,ident)
            if not row or (owner is not None and row.owner!=owner):return False
            s.delete(row);s.commit();return True

    def user(self,ident):
        with Session(self.engine) as s:
            row=s.get(User,ident)
            return (row.password_hash,row.role) if row else None
    def add_user(self,ident,password_hash,role):
        with Session(self.engine) as s:
            s.add(User(id=ident,password_hash=password_hash,role=role));s.commit()
    def audit(self,ident,created_at,ciphertext):
        with Session(self.engine) as s:
            s.add(Audit(id=ident,created_at=created_at,ciphertext=ciphertext));s.commit()
    def purge(self,cutoff):
        with Session(self.engine) as s:
            a=s.execute(delete(Document).where(Document.created_at<cutoff)).rowcount
            b=s.execute(delete(Audit).where(Audit.created_at<cutoff)).rowcount
            s.commit()
            return {"documents":a,"events":b}
