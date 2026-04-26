import os
import random
import sqlalchemy as sq

from sqlalchemy.orm import sessionmaker

from telebot import types, TeleBot, custom_filters
from telebot.storage import StateMemoryStorage
from telebot.handler_backends import State, StatesGroup

from db_utils import load_fixtures
from models import create_tables, Word


DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Antinew-1981")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "translater_db")

DSN = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
print('DSN:', DSN)

engine = sq.create_engine(DSN)
create_tables(engine)

Session = sessionmaker(bind=engine)

session = Session()
load_fixtures(session)
session.close()


print('Start telegram bot...')

state_storage = StateMemoryStorage()

token_bot = '8732917261:AAGynvjbCRT3oqltXpJ_K3o7DorcVRVQOCQ'
bot = TeleBot(token_bot, state_storage=state_storage)


class Command:
    ADD_WORD = 'Добавить слово ➕'
    DELETE_WORD = 'Удалить слово🔙'
    NEXT = 'Дальше ⏭'


class MyStates(StatesGroup):
    target_word = State()
    add_target_word = State()
    add_translate_word = State()


def show_hint(*lines):
    return '\n'.join(lines)


def show_target(data):
    return f"{data['target_word']} -> {data['translate_word']}"


def get_random_word():
    session = Session()

    word = (
        session.query(Word)
        .order_by(sq.func.random())
        .first()
    )

    session.close()
    return word


def get_other_words(current_word_id, limit=4):
    session = Session()

    words = (
        session.query(Word)
        .filter(Word.id != current_word_id)
        .order_by(sq.func.random())
        .limit(limit)
        .all()
    )

    result = [word.target_word for word in words]

    session.close()
    return result


def delete_word_from_db(word_id):
    session = Session()

    word = session.query(Word).filter(Word.id == word_id).first()

    if word:
        session.delete(word)
        session.commit()

    session.close()


def add_word_to_db(target_word, translate_word):
    session = Session()

    try:
        print('Пробую добавить:', target_word, translate_word)

        existing_word = (
            session.query(Word)
            .filter(Word.target_word == target_word)
            .first()
        )

        if existing_word:
            print('Такое слово уже есть:', existing_word)
            return False

        word = Word(
            target_word=target_word,
            translate_word=translate_word
        )

        session.add(word)
        session.commit()

        print('Добавлено в БД. ID:', word.id)

        return True

    except Exception as error:
        session.rollback()
        print('Ошибка при добавлении в БД:', error)
        return False

    finally:
        session.close()


def build_keyboard(target_word, other_words):
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)

    buttons = [types.KeyboardButton(target_word)]

    for word in other_words:
        buttons.append(types.KeyboardButton(word))

    random.shuffle(buttons)

    markup.add(*buttons)

    markup.add(
        types.KeyboardButton(Command.NEXT),
        types.KeyboardButton(Command.ADD_WORD),
        types.KeyboardButton(Command.DELETE_WORD)
    )

    return markup


@bot.message_handler(commands=['cards', 'start'])
def create_cards(message):
    word = get_random_word()

    if not word:
        bot.send_message(
            message.chat.id,
            'В базе пока нет слов. Нажмите "Добавить слово ➕".'
        )
        return

    target_word = word.target_word
    translate = word.translate_word
    others = get_other_words(word.id)

    markup = build_keyboard(target_word, others)

    greeting = f"Выбери перевод слова:\n🇷🇺 {translate}"

    bot.send_message(message.chat.id, greeting, reply_markup=markup)

    bot.set_state(message.from_user.id, MyStates.target_word, message.chat.id)

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['word_id'] = word.id
        data['target_word'] = target_word
        data['translate_word'] = translate
        data['other_words'] = others


@bot.message_handler(func=lambda message: message.text == Command.NEXT)
def next_cards(message):
    create_cards(message)


@bot.message_handler(func=lambda message: message.text == Command.DELETE_WORD)
def delete_word(message):
    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        word_id = data.get('word_id')
        target_word = data.get('target_word')

    if not word_id:
        bot.send_message(message.chat.id, 'Сначала нужно открыть карточку.')
        return

    delete_word_from_db(word_id)

    bot.send_message(
        message.chat.id,
        f'Слово "{target_word}" удалено из базы данных.'
    )

    create_cards(message)


@bot.message_handler(func=lambda message: message.text == Command.ADD_WORD)
def add_word(message):
    bot.set_state(message.from_user.id, MyStates.add_target_word, message.chat.id)
    bot.send_message(message.chat.id, 'Введите английское слово:')


@bot.message_handler(state=MyStates.add_target_word)
def add_target_word(message):
    target_word = message.text.strip()

    if not target_word:
        bot.send_message(message.chat.id, 'Слово не должно быть пустым. Введите английское слово:')
        return

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['new_target_word'] = target_word

    bot.set_state(message.from_user.id, MyStates.add_translate_word, message.chat.id)

    bot.send_message(message.chat.id, 'Введите перевод слова:')


@bot.message_handler(state=MyStates.add_translate_word)
def add_translate_word(message):
    print('Сработал add_translate_word')
    translate_word = message.text.strip()

    if not translate_word:
        bot.send_message(message.chat.id, 'Перевод не должен быть пустым. Введите перевод:')
        return

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        target_word = data.get('new_target_word')

    is_added = add_word_to_db(target_word, translate_word)

    bot.delete_state(message.from_user.id, message.chat.id)

    if not is_added:
        bot.send_message(
            message.chat.id,
            f'Слово "{target_word}" уже есть в базе данных.'
        )
    else:
        bot.send_message(
            message.chat.id,
            f'Слово добавлено:\n{target_word} -> {translate_word}'
        )

    create_cards(message)


@bot.message_handler(state=MyStates.target_word, content_types=['text'])
def message_reply(message):
    text = message.text.strip()

    with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        target_word = data['target_word']
        translate_word = data['translate_word']
        other_words = data['other_words']

    if text == target_word:
        hint = show_hint(
            "Правильно.",
            f"{target_word} -> {translate_word}"
        )

        markup = build_keyboard(target_word, other_words)

        bot.send_message(message.chat.id, hint, reply_markup=markup)
        return

    updated_other_words = []

    for word in other_words:
        if word == text:
            updated_other_words.append(word + ' ❌')
        else:
            updated_other_words.append(word)

    hint = show_hint(
        "Допущена ошибка!",
        f"Попробуй ещё раз вспомнить слово 🇷🇺 {translate_word}"
    )

    markup = build_keyboard(target_word, updated_other_words)

    bot.send_message(message.chat.id, hint, reply_markup=markup)


bot.add_custom_filter(custom_filters.StateFilter(bot))

bot.infinity_polling(skip_pending=True)