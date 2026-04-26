import sqlalchemy as sq
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class Word(Base):
    __tablename__ = 'words'

    id = sq.Column(sq.Integer, primary_key=True)
    target_word = sq.Column(sq.String(255), unique=True, nullable=False)
    translate_word = sq.Column(sq.String(255), nullable=False)

    def __str__(self):
        return f"Word(id={self.id}, target_word='{self.target_word}', translate_word='{self.translate_word}')"


def create_tables(engine):
    Base.metadata.create_all(engine)