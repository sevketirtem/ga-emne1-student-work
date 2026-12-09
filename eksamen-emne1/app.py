from flask import Flask, abort, flash, redirect, render_template, request, url_for
import mysql.connector

from config_local import DB_CONFIG
from database import Database
from validation import validate_stay

app = Flask(__name__)
app.url_map.strict_slashes = False
# Development-only secret, needed by flash(). Must come from config in production.
app.secret_key = "dev-only-secret-change-in-production"
db = Database(DB_CONFIG)


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    app.logger.error("Database error: %s", error)
    message = "The database is not available right now. Please try again later."
    return render_template("error.html", message=message), 503


@app.errorhandler(404)
def handle_not_found(error):
    message = "Not found: that page or stay does not exist."
    return render_template("error.html", message=message), 404


def show_form(title, action, values, errors=None, status=200):
    """Render the stay form (used by both add and edit)."""
    html = render_template(
        "stay_form.html",
        title=title,
        action=action,
        values=values,
        errors=errors or [],
        pets=db.get_pets(),
        rooms=db.get_rooms(),
    )
    return html, status


@app.route("/")
def index():
    return redirect(url_for("list_stays"))


@app.route("/stays")
def list_stays():
    stays = db.get_stays()
    return render_template("stays.html", stays=stays)


@app.route("/stays/add", methods=["GET", "POST"])
def add_stay():
    if request.method == "GET":
        return show_form("Add stay", url_for("add_stay"), {})

    errors, raw, parsed = validate_stay(request.form, db)
    if errors:
        return show_form("Add stay", url_for("add_stay"), raw, errors, 400)

    db.insert_stay(
        parsed["pet_id"], parsed["room_id"], parsed["check_in"], parsed["check_out"]
    )
    flash("Stay added.")
    return redirect(url_for("list_stays"), code=303)


@app.route("/stays/<int:stay_id>/edit", methods=["GET", "POST"])
def edit_stay(stay_id):
    stay = db.get_stay(stay_id)
    if stay is None:
        abort(404)

    title = "Edit stay"
    action = url_for("edit_stay", stay_id=stay_id)

    if request.method == "GET":
        values = {
            "pet_id": str(stay.pet_id),
            "room_id": str(stay.room_id),
            "check_in": str(stay.check_in),
            "check_out": str(stay.check_out),
        }
        return show_form(title, action, values)

    errors, raw, parsed = validate_stay(request.form, db, exclude_stay_id=stay_id)
    if errors:
        return show_form(title, action, raw, errors, 400)

    db.update_stay(
        stay_id,
        parsed["pet_id"],
        parsed["room_id"],
        parsed["check_in"],
        parsed["check_out"],
    )
    flash("Stay updated.")
    return redirect(url_for("list_stays"), code=303)


@app.route("/stays/<int:stay_id>/delete", methods=["POST"])
def delete_stay(stay_id):
    if db.get_stay(stay_id) is None:
        abort(404)
    db.delete_stay(stay_id)
    flash("Stay deleted.")
    return redirect(url_for("list_stays"), code=303)
