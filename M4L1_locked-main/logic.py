import sqlite3
from config import DATABASE, MOVIE_DB

class DatabaseManager:
    def __init__(self, database=DATABASE):
        self.database = database
        self.movie_db = MOVIE_DB

    def create_tables(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    user_name TEXT
                )
            ''')
        conn.commit()

    def add_user(self, user_id, user_name):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('INSERT OR IGNORE INTO users VALUES (?, ?)', (user_id, user_name))
        conn.commit()

    def get_users(self):
        conn = sqlite3.connect(self.database)
        with conn:
            cur = conn.cursor()
            cur.execute('SELECT user_id FROM users')
            return [x[0] for x in cur.fetchall()]

    # --- ФИЛЬМЫ ---

    def get_all_genres(self):
        conn = sqlite3.connect(self.movie_db)
        with conn:
            cur = conn.cursor()
            cur.execute('SELECT genre_id, genre FROM genres ORDER BY genre')
            return cur.fetchall()

    def get_movies_by_genre(self, genre_id, limit=5):
        conn = sqlite3.connect(self.movie_db)
        with conn:
            cur = conn.cursor()
            cur.execute('''
                SELECT m.title, m.release_date, m.vote_average,
                       m.overview, d.name
                FROM movies m
                JOIN movies_genres mg ON m.id = mg.movie_id
                LEFT JOIN directors d ON m.director_id = d.id
                WHERE mg.genre_id = ?
                ORDER BY m.vote_average DESC, m.vote_count DESC
                LIMIT ?
            ''', (genre_id, limit))
            return cur.fetchall()

    def search_movie(self, query):
        conn = sqlite3.connect(self.movie_db)
        with conn:
            cur = conn.cursor()
            cur.execute('''
                SELECT m.title, m.release_date, m.vote_average,
                       m.overview, d.name
                FROM movies m
                LEFT JOIN directors d ON m.director_id = d.id
                WHERE m.title LIKE ? OR d.name LIKE ?
                ORDER BY m.vote_average DESC
                LIMIT 5
            ''', (f'%{query}%', f'%{query}%'))
            return cur.fetchall()

    def get_random_movie(self):
        conn = sqlite3.connect(self.movie_db)
        with conn:
            cur = conn.cursor()
            cur.execute('''
                SELECT m.title, m.release_date, m.vote_average,
                       m.overview, d.name
                FROM movies m
                LEFT JOIN directors d ON m.director_id = d.id
                ORDER BY RANDOM()
                LIMIT 1
            ''')
            return cur.fetchone()

    def get_movie_genres(self, title):
        conn = sqlite3.connect(self.movie_db)
        with conn:
            cur = conn.cursor()
            cur.execute('''
                SELECT g.genre
                FROM movies m
                JOIN movies_genres mg ON m.id = mg.movie_id
                JOIN genres g ON mg.genre_id = g.genre_id
                WHERE m.title = ?
            ''', (title,))
            return [x[0] for x in cur.fetchall()]
