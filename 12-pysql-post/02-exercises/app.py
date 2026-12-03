import mysql.connector

from flask import Flask, redirect, render_template, request
import database
from database import get_cities

app = Flask(__name__)
app.url_map.strict_slashes = False

@app.route("/")
def index():
    return render_template("index.html", heading="Lesson 12: World exploring")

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

@app.route("/add", methods=["GET", "POST"])
def add_city():
    if request.method == "GET":
        return render_template("city_form.html", name="", city_id=None)

    name = request.form.get("name", "").strip()
    if not name or len(name) > 35:
        return "City name must be 1 to 35 characters.", 400

    database.insert_city(name)
    return redirect("/cities", code=303)


@app.route("/city/<int:city_id>")
def show_city(city_id):
    city = database.get_city(city_id)
    if city is None:
        return "City not found", 404

    return render_template("city_form.html", name=city.name, city_id=city.id)


@app.route("/edit/<int:city_id>", methods=["POST"])
def edit_city(city_id):
    name = request.form.get("name", "").strip()
    if not name or len(name) > 35:
        return "City name must be 1 to 35 characters.", 400

    database.update_city(city_id, name)
    return redirect(f"/city/{city_id}", code=303)


@app.route("/delete/<int:city_id>", methods=["POST"])
def delete_city(city_id):
    database.delete_city(city_id)
    return redirect("/cities", code=303)
