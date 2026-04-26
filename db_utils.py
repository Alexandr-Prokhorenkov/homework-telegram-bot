import json

from models import Word


def load_fixtures(session, path="fixtures/words_data.json"):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    for record in data:
        fields = record["fields"]

        exists = session.query(Word).filter_by(
            target_word=fields["target_word"]
        ).first()

        if exists:
            continue

        obj = Word(**fields)
        session.add(obj)

    session.commit()