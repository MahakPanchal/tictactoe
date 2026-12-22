
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, urlencode
import os
import mimetypes
import json

from database import (
    get_or_create_player,
    get_player_id,
    save_game,
    get_player_score
)


# Project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# HTML pages
PAGES = {
    "/": "index.html",
    "/mode": "mode.html",
    "/players": "players.html",
    "/game": "game.html",
    "/result": "result.html"
}


class TicTacToeHandler(BaseHTTPRequestHandler):

    # Send response
    def send_response_content(self, content, content_type, status=200):

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()

        self.wfile.write(content)

    # Send JSON response
    def send_json(self, data, status=200):

        content = json.dumps(data).encode("utf-8")

        self.send_response_content(
            content,
            "application/json; charset=utf-8",
            status
        )

    # Register players and open game
    def handle_game_request(self, query):

        mode = query.get("mode", ["PvP"])[0]

        player1 = query.get("player1", [""])[0].strip()
        player2 = query.get("player2", [""])[0].strip()

        # If IDs are already present, serve the game page
        if query.get("player1_id") and query.get("player2_id"):

            self.serve_html("game.html")
            return

        # Validate game mode
        if mode not in ["PvP", "PvC"]:

            self.send_error(400, "Invalid Game Mode")
            return

        # Validate Player 1
        if not player1:

            self.send_error(400, "Player 1 Username Required")
            return

        if player1.casefold() == "computer":

            self.send_error(400, "Computer Username Is Reserved")
            return

        # Validate Player 2 in PvP
        if mode == "PvP":

            if not player2:

                self.send_error(400, "Player 2 Username Required")
                return

            if player2.casefold() == "computer":

                self.send_error(400, "Computer Username Is Reserved")
                return

            if player1.casefold() == player2.casefold():

                self.send_error(
                    400,
                    "Both Players Must Have Different Usernames"
                )
                return

        else:

            player2 = "Computer"

        # Register Player 1
        player1_id = get_or_create_player(player1)

        if player1_id is None:

            self.send_error(500, "Player 1 Registration Failed")
            return

        # Register Player 2 or get Computer ID
        if mode == "PvP":

            player2_id = get_or_create_player(player2)

        else:

            player2_id = get_player_id("Computer")

        if player2_id is None:

            self.send_error(500, "Player 2 Registration Failed")
            return

        # Redirect to game with registered player details
        game_parameters = {
            "mode": mode,
            "player1": player1,
            "player2": player2,
            "player1_id": player1_id,
            "player2_id": player2_id
        }

        location = "/game?" + urlencode(game_parameters)

        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    # Serve HTML page
    def serve_html(self, filename):

        file_path = os.path.join(
            BASE_DIR,
            "templates",
            filename
        )

        if os.path.isfile(file_path):

            with open(file_path, "rb") as file:

                content = file.read()

            self.send_response_content(
                content,
                "text/html; charset=utf-8"
            )

        else:

            self.send_error(404, "HTML Page Not Found")

    # GET request
    def do_GET(self):

        parsed_url = urlparse(self.path)

        path = parsed_url.path

        query = parse_qs(parsed_url.query)

        # Player registration and game page
        if path == "/game":

            self.handle_game_request(query)
            return

        # Get player scores
        if path == "/api/scores":

            try:

                # Firebase IDs are strings, not integers
                player1_id = query.get("player1_id", [""])[0].strip()
                player2_id = query.get("player2_id", [""])[0].strip()

                if not player1_id or not player2_id:

                    raise ValueError("Player IDs Required")

                score1 = get_player_score(player1_id)
                score2 = get_player_score(player2_id)

                self.send_json({
                    "success": True,
                    "X": score1,
                    "O": score2
                })

            except (ValueError, TypeError) as e:

                self.send_json({
                    "success": False,
                    "message": str(e)
                }, 400)

            except Exception as e:

                print("Score API Error:", e)

                self.send_json({
                    "success": False,
                    "message": "Unable To Load Scores"
                }, 500)

            return

        # Serve HTML pages
        if path in PAGES:

            self.serve_html(PAGES[path])
            return

        # Serve CSS, JavaScript and images
        if path.startswith("/static/"):

            relative_path = path[len("/static/"):]

            file_path = os.path.realpath(
                os.path.join(BASE_DIR, "static", relative_path)
            )

            static_directory = os.path.realpath(
                os.path.join(BASE_DIR, "static")
            )

            if not file_path.startswith(static_directory + os.sep):

                self.send_error(403, "Access Denied")
                return

            if os.path.isfile(file_path):

                with open(file_path, "rb") as file:

                    content = file.read()

                content_type = mimetypes.guess_type(file_path)[0]

                if content_type is None:

                    content_type = "application/octet-stream"

                self.send_response_content(content, content_type)

            else:

                self.send_error(404, "Static File Not Found")

        else:

            self.send_error(404, "Page Not Found")

    # POST request
    def do_POST(self):

        path = urlparse(self.path).path

        # Save completed match
        if path == "/api/save-result":

            try:

                content_length = int(
                    self.headers.get("Content-Length", 0)
                )

                if content_length <= 0 or content_length > 10000:

                    self.send_json({
                        "success": False,
                        "message": "Invalid Request Size"
                    }, 400)

                    return

                body = self.rfile.read(content_length)

                data = json.loads(body.decode("utf-8"))

                # Firebase IDs must remain strings
                player1_id = str(data.get("player1_id", "")).strip()
                player2_id = str(data.get("player2_id", "")).strip()

                mode = data.get("mode")
                winner = data.get("winner")

                # Validate game mode
                if mode not in ["PvP", "PvC"]:

                    raise ValueError("Invalid Game Mode")

                # Validate player IDs
                if not player1_id or not player2_id:

                    raise ValueError("Invalid Player IDs")

                # Validate Computer Player
                if mode == "PvC":

                    computer_id = get_player_id("Computer")

                    if not computer_id or player2_id != computer_id:

                        raise ValueError("Invalid Computer Player")

                # Determine winner and result
                if winner == "X":

                    winner_id = player1_id
                    result = "Win"

                elif winner == "O":

                    winner_id = player2_id
                    result = "Win"

                elif winner == "Draw":

                    winner_id = None
                    result = "Draw"

                else:

                    raise ValueError("Invalid Match Result")

                # Save match in Firebase
                saved = save_game(
                    player1_id,
                    player2_id,
                    mode,
                    winner_id,
                    result
                )

                if saved:

                    self.send_json({
                        "success": True,
                        "message": "Match Saved Successfully"
                    })

                else:

                    self.send_json({
                        "success": False,
                        "message": "Unable To Save Match"
                    }, 500)

            except (ValueError, TypeError, json.JSONDecodeError) as e:

                self.send_json({
                    "success": False,
                    "message": str(e)
                }, 400)

            except Exception as e:

                print("API Error:", e)

                self.send_json({
                    "success": False,
                    "message": "Server Error"
                }, 500)

        else:

            self.send_error(404, "API Not Found")


# Start server
if __name__ == "__main__":

    HOST = "0.0.0.0"

    PORT = int(os.environ.get("PORT", 8000))

    server = HTTPServer((HOST, PORT), TicTacToeHandler)

    print("-----------------------------------")
    print("       TIC TAC TOE GAME")
    print("-----------------------------------")
    print("Server started successfully!")
    print(f"Server running on port: {PORT}")
    print("-----------------------------------")

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        print("\nServer stopped.")

    finally:

        server.server_close()
