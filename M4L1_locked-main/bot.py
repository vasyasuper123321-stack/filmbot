from telebot import TeleBot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config import API_TOKEN, DATABASE
from logic import DatabaseManager

bot = TeleBot(API_TOKEN)
manager = DatabaseManager(DATABASE)

def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton('🎬 Выбрать жанр'), KeyboardButton('🎲 Случайный фильм'))
    markup.add(KeyboardButton('🔍 Поиск фильма'), KeyboardButton('ℹ️ Помощь'))
    return markup

def format_movie(title, release_date, vote_average, overview, director, genres=None):
    year = str(release_date)[:4] if release_date else '—'
    text = (
        f"🎬 *{title}* ({year})\n"
        f"⭐ Рейтинг: {vote_average}\n"
        f"🎥 Режиссёр: {director or '—'}\n"
    )
    if genres:
        text += f"🎭 Жанры: {', '.join(genres)}\n"
    if overview:
        text += f"\n📖 {overview}"
    return text

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    username = message.from_user.username or "Без имени"
    manager.add_user(user_id, username)
    bot.reply_to(
        message,
        f"Привет, {username}! Я бот-консультант по фильмам.\n"
        "Выбери жанр, найди фильм по названию/режиссёру или доверься случаю!",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == 'ℹ️ Помощь')
def help_msg(message):
    bot.send_message(
        message.chat.id,
        "Команды:\n"
        "🎬 Выбрать жанр — подборка лучших фильмов жанра\n"
        "🎲 Случайный фильм — случайная рекомендация\n"
        "🔍 Поиск фильма — по названию или режиссёру"
    )

@bot.message_handler(func=lambda m: m.text == '🎬 Выбрать жанр')
def choose_genre(message):
    genres = manager.get_all_genres()
    markup = InlineKeyboardMarkup(row_width=2)
    for g_id, g_name in genres:
        markup.add(InlineKeyboardButton(g_name, callback_data=f"genre_{g_id}"))
    bot.send_message(message.chat.id, "Выберите жанр:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith('genre_'))
def genre_callback(call):
    genre_id = int(call.data.split('_')[1])
    movies = manager.get_movies_by_genre(genre_id)
    if not movies:
        bot.answer_callback_query(call.id, "В этом жанре пока нет фильмов 😔")
        return
    bot.answer_callback_query(call.id)
    for title, release_date, vote_average, overview, director in movies:
        genres = manager.get_movie_genres(title)
        bot.send_message(
            call.message.chat.id,
            format_movie(title, release_date, vote_average, overview, director, genres),
            parse_mode='Markdown'
        )

@bot.message_handler(func=lambda m: m.text == '🎲 Случайный фильм')
def random_movie(message):
    movie = manager.get_random_movie()
    if not movie:
        bot.send_message(message.chat.id, "База фильмов пуста.")
        return
    title, release_date, vote_average, overview, director = movie
    genres = manager.get_movie_genres(title)
    bot.send_message(
        message.chat.id,
        "🎲 *Случайный выбор:*\n\n" + format_movie(title, release_date, vote_average, overview, director, genres),
        parse_mode='Markdown'
    )

user_search_mode = set()

@bot.message_handler(func=lambda m: m.text == '🔍 Поиск фильма')
def search_prompt(message):
    user_search_mode.add(message.chat.id)
    bot.send_message(message.chat.id, "Введите название фильма или имя режиссёра:")

@bot.message_handler(func=lambda m: m.chat.id in user_search_mode)
def search_process(message):
    user_search_mode.discard(message.chat.id)
    query = message.text.strip()
    results = manager.search_movie(query)
    if not results:
        bot.send_message(message.chat.id, "Ничего не найдено. Попробуйте другой запрос.")
        return
    for title, release_date, vote_average, overview, director in results:
        genres = manager.get_movie_genres(title)
        bot.send_message(
            message.chat.id,
            format_movie(title, release_date, vote_average, overview, director, genres),
            parse_mode='Markdown'
        )

if __name__ == '__main__':
    manager.create_tables()
    bot.polling(none_stop=True)
