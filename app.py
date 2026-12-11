from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "EasyRankFinder V20000 Live"

@app.route("/api/data")
def data():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
