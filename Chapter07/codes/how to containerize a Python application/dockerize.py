#!/usr/bin/env python3

from flask import Flask
app = Flask(__name__)
@app.route("/")
def hello():
    return "Hello World!"
if __name__ == "__main__":
    # Never use debug=True here: on 0.0.0.0 the Werkzeug debugger would let anyone
    # who can reach the port run code.
    app.run(host="0.0.0.0", port=int("5000"), debug=False)