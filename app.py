import base64
from io import BytesIO

import qrcode
from flask import Flask, render_template, request, redirect, url_for, flash

import database
import models

app = Flask(__name__)
app.secret_key = "pcb-dev-secret-change-me"


@app.route("/")
def home():
    matches = models.get_all_matches()
    return render_template("home.html", matches=matches)


@app.route("/match/<int:match_id>")
def seat_map(match_id):
    match = models.get_match(match_id)
    if not match:
        flash("That match doesn't exist.")
        return redirect(url_for("home"))

    grouped_seats, tier_stats = models.get_seats_for_match(match_id)
    return render_template(
        "seat_map.html", match=match, grouped_seats=grouped_seats, tier_stats=tier_stats
    )


@app.route("/book/<int:seat_id>", methods=["GET", "POST"])
def book_seat(seat_id):
    seat = models.get_seat(seat_id)
    if not seat:
        flash("That seat doesn't exist.")
        return redirect(url_for("home"))

    match = models.get_match(seat["match_id"])

    if seat["status"] == "booked":
        flash("Sorry — that seat was just booked by someone else.")
        return redirect(url_for("seat_map", match_id=seat["match_id"]))

    _, tier_stats = models.get_seats_for_match(seat["match_id"])
    stats = tier_stats[seat["tier"]]
    price = models.calculate_price(match["base_price"], seat["tier"], stats["sold"], stats["total"])

    if request.method == "POST":
        fan_name = request.form.get("fan_name", "").strip()
        fan_email = request.form.get("fan_email", "").strip()

        if not fan_name or not fan_email:
            flash("Please fill in both your name and email.")
            return render_template("booking_form.html", seat=seat, match=match, price=price)

        booking_id, error = models.book_seat(seat_id, fan_name, fan_email, price)
        if error:
            flash(error)
            return redirect(url_for("seat_map", match_id=seat["match_id"]))

        return redirect(url_for("confirmation", booking_id=booking_id))

    return render_template("booking_form.html", seat=seat, match=match, price=price)


@app.route("/confirmation/<int:booking_id>")
def confirmation(booking_id):
    booking = models.get_booking(booking_id)
    if not booking:
        flash("Booking not found.")
        return redirect(url_for("home"))

    match = models.get_match(booking["match_id"])

    qr_img = qrcode.make(booking["ticket_code"])
    buffer = BytesIO()
    qr_img.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return render_template("confirmation.html", booking=booking, match=match, qr_base64=qr_base64)


@app.route("/admin")
def admin():
    bookings = models.get_all_bookings()
    stats = models.get_dashboard_stats()
    return render_template("admin.html", bookings=bookings, stats=stats)

if __name__ == "__main__":
    database.init_db()
    database.seed_data()
    app.run(debug=True)