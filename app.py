"""
Flask server for the Wumpus World agent.
Run: python app.py
"""

from flask import Flask, jsonify, request, render_template
from wumpus_world import WumpusWorld

app = Flask(__name__)

# Active game session
game: WumpusWorld | None = None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new_game", methods=["POST"])
def new_game():
    global game
    data = request.json or {}
    rows     = max(3, min(10, int(data.get("rows", 4))))
    cols     = max(3, min(10, int(data.get("cols", 4))))
    num_pits = max(1, min(rows*cols//3, int(data.get("pits", max(1, (rows*cols)//6)))))
    game = WumpusWorld(rows, cols, num_pits)
    return jsonify(game.get_state())


@app.route("/api/state", methods=["GET"])
def state():
    if game is None:
        return jsonify({"error": "No active game"}), 400
    return jsonify(game.get_state())


@app.route("/api/step", methods=["POST"])
def step():
    if game is None:
        return jsonify({"error": "No active game"}), 400
    state = game.agent_step()
    return jsonify(state)


@app.route("/api/reveal", methods=["POST"])
def reveal():
    if game is None:
        return jsonify({"error": "No active game"}), 400
    state = game.reveal_all()
    return jsonify(state)


@app.route("/api/kb_info", methods=["GET"])
def kb_info():
    if game is None:
        return jsonify({"error": "No active game"}), 400
    clauses = [sorted(list(c)) for c in list(game.kb.clauses)[:50]]
    return jsonify({
        "total_clauses": len(game.kb.clauses),
        "inference_steps": game.kb.inference_steps,
        "sample_clauses": clauses,
    })


if __name__ == "__main__":
    print("="*60)
    print("  Wumpus World — Knowledge-Based Pathfinding Agent")
    print("  Open http://localhost:5000 in your browser")
    print("="*60)
    app.run(debug=True, port=5000)
