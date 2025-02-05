from sqlalchemy import Column, Integer, BigInteger, ForeignKey, PrimaryKeyConstraint
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class PageLink(Base):
    __tablename__ = 'page_link'

    pl_from = Column(Integer, nullable=False, primary_key=True, default=0)
    pl_target_id = Column(BigInteger, nullable=True, primary_key=True)
    pl_from_namespace = Column(Integer, nullable=False, default=0, index=True)

    __table_args__ = (
        PrimaryKeyConstraint('pl_from', 'pl_target_id'),
    )
