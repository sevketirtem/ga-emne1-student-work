import mysql.connector

from flask import Flask, render_template, request
from database import get_cities

app = Flask(__name__)
app.url_map.strict_slashes = False

@app.route("/")
def index():
    return render_template("index.html", heading="World exploring Jinja")

@app.route("/about")
def about():
    return render_template("about.html", author="Şevket")

@app.route("/greet")
def greet():
    name = request.args.get("name", "Guest").strip() or "Guest"
    return render_template("greet.html", name=name)


@app.route("/cities")
def cities():
    code = request.args.get("country", "NOR").strip().upper()

    if len(code) != 3 or not (code.isascii() and code.isalpha()):
        error = "Country code must be exactly 3 letters, for example NOR."
        return render_template("cities.html", code=code, rows=[], error=error), 400

    try:
        rows = get_cities(code)
    except mysql.connector.Error:
        app.logger.exception("Database error while fetching cities for %s", code)
        error = "The database is currently unavailable. Please try again later."
        return render_template("cities.html", code=code, rows=[], error=error), 503

    return render_template("cities.html", code=code, rows=rows, count=len(rows), error=None)