import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


def get_connection():
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )

        return connection

    except Error as e:
        print("Database Connection Error:", e)
        return None


def initialize_database():

    connection = get_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO Players (username)
            VALUES ('Computer')
            ON DUPLICATE KEY UPDATE username = username
        """)

        connection.commit()

        print("Database Connected Successfully!")
        print("Computer Player Ready!")

    except Error as e:
        print("Initialization Error:", e)

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_or_create_player(username):

    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO Players (username)
            VALUES (%s)
            ON DUPLICATE KEY UPDATE player_id = LAST_INSERT_ID(player_id)
        """, (username,))

        connection.commit()

        return cursor.lastrowid

    except Error as e:
        print("Player Error:", e)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_player_id(username):

    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT player_id
            FROM Players
            WHERE username = %s
        """, (username,))

        result = cursor.fetchone()

        return result[0] if result else None

    except Error as e:
        print("Player Search Error:", e)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()


def save_game(player_x_id, player_o_id, game_mode, winner_id, result):

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO Game_History
            (player_x_id, player_o_id, game_mode, winner, result)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            player_x_id,
            player_o_id,
            game_mode,
            winner_id,
            result
        ))

        connection.commit()

        print("Match Saved Successfully!")

        return True

    except Error as e:
        print("Game Save Error:", e)
        return False

    finally:
        if cursor:
            cursor.close()

        connection.close()


def get_player_score(player_id):

    connection = get_connection()

    if connection is None:
        return 0

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM Game_History
            WHERE winner = %s
        """, (player_id,))

        result = cursor.fetchone()

        return result[0]

    except Error as e:
        print("Score Error:", e)
        return 0

    finally:
        if cursor:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    initialize_database()