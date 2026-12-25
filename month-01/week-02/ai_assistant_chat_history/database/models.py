from sqlalchemy import String, JSON
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped, mapped_column

class Base(DeclarativeBase):
  pass

class Conversation(Base):

   __tablename__ = "conversations"

   id: Mapped[str] = mapped_column(
      String(100),
      primary_key=True
   )

   message: Mapped[list] = mapped_column(
      JSON,
      default=list,
      nullable=False
   )

