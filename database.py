import firebase_admin
from firebase_admin import credentials, firestore
import os
import json
import hashlib


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# Firebase Initialization
def initialize_firebase():

    if firebase_admin._apps:
        return

    credentials_json = os.getenv(
        "FIREBASE_CREDENTIALS_JSON", ""
    ).strip()

    if credentials_json:

        try:
            credentials_data = json.loads(credentials_json)

            firebase_credentials = credentials.Certificate(
                credentials_data
            )

        except Exception as e:
            print("Firebase Credentials Error:", repr(e))
            raise

    else:

        credentials_path = os.path.join(
            BASE_DIR, "serviceAccountKey.json"
        )

        if not os.path.exists(credentials_path):
            raise FileNotFoundError(
                "Firebase credentials not found. "
                "Check FIREBASE_CREDENTIALS_JSON in Render."
            )

        firebase_credentials = credentials.Certificate(
            credentials_path
        )

    firebase_admin.initialize_app(firebase_credentials)

    print("Firebase Connected Successfully!")


# Firestore Database
def get_connection():

    try:
        initialize_firebase()

        db = firestore.client()

        return db

    except Exception as e:

        print("Firebase Connection Error:", repr(e))

        return None


# Generate Unique Player ID
def generate_player_id(username):

    username = username.strip().casefold()

    return hashlib.sha256(
        username.encode("utf-8")
    ).hexdigest()


# Initialize Database
def initialize_database():

    db = get_connection()

    if db is None:
        return

    try:

        player_id = generate_player_id("Computer")

        player_ref = db.collection("Players").document(player_id)

        if not player_ref.get().exists:

            player_ref.set({
                "player_id": player_id,
                "username": "Computer",
                "created_at": firestore.SERVER_TIMESTAMP
            })

        print("Firebase Database Ready!")
        print("Computer Player Ready!")

    except Exception as e:

        print("Initialization Error:", repr(e))


# Create or Get Player
def get_or_create_player(username):

    db = get_connection()

    if db is None:
        return None

    try:

        username = username.strip()

        if not username:
            return None

        player_id = generate_player_id(username)

        player_ref = db.collection("Players").document(player_id)

        player_doc = player_ref.get()

        if player_doc.exists:
            return player_id

        player_ref.create({
            "player_id": player_id,
            "username": username,
            "created_at": firestore.SERVER_TIMESTAMP
        })

        print("Player Created Successfully!")

        return player_id

    except Exception as e:

        print("Player Error:", repr(e))

        return None


# Get Player ID
def get_player_id(username):

    db = get_connection()

    if db is None:
        return None

    try:

        player_id = generate_player_id(username)

        player_ref = db.collection("Players").document(player_id)

        player_doc = player_ref.get()

        if player_doc.exists:
            return player_id

        return None

    except Exception as e:

        print("Player Search Error:", repr(e))

        return None


# Save Game
def save_game(player_x_id, player_o_id, game_mode, winner_id, result):

    db = get_connection()

    if db is None:
        return False

    try:

        game_data = {
            "player_x_id": player_x_id,
            "player_o_id": player_o_id,
            "game_mode": game_mode,
            "winner": winner_id,
            "result": result,
            "created_at": firestore.SERVER_TIMESTAMP
        }

        db.collection("Game_History").add(game_data)

        print("Match Saved Successfully!")

        return True

    except Exception as e:

        print("Game Save Error:", repr(e))

        return False


# Get Player Score
def get_player_score(player_id):

    db = get_connection()

    if db is None:
        return 0

    try:

        games = db.collection("Game_History").where(
            "winner", "==", player_id
        ).stream()

        return sum(1 for game in games)

    except Exception as e:

        print("Score Error:", repr(e))

        return 0


if __name__ == "__main__":

    initialize_database()