import uuid
from datetime import datetime

from database import get_connection, TIER_CONFIG


def get_all_matches():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM matches ORDER BY match_date").fetchall()
        return [dict(r) for r in rows]


def get_match(match_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM matches WHERE id = ?", (match_id,)).fetchone()
        return dict(row) if row else None

def calculate_price(base_price, tier, sold, total):
    """
    price = base_price * tier_multiplier * demand_multiplier

    Demand multiplier rises as a tier sells out, so early buyers get
    the best price and prices climb as a stand fills up.
    """
    tier_multiplier = TIER_CONFIG[tier]["multiplier"]
    demand_ratio = sold / total if total else 0

    if demand_ratio >= 0.9:
        demand_multiplier = 1.5
    elif demand_ratio >= 0.7:
        demand_multiplier = 1.25
    elif demand_ratio >= 0.4:
        demand_multiplier = 1.1
    else:
        demand_multiplier = 1.0

    price = base_price * tier_multiplier * demand_multiplier
    return round(price / 10) * 10  # round to nearest 10 PKR


def get_seats_for_match(match_id):
    """Returns (grouped_seats_by_tier, tier_stats) with live prices attached."""
    match = get_match(match_id)
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM seats WHERE match_id = ? ORDER BY tier, seat_number",
            (match_id,),
        ).fetchall()
    seats = [dict(r) for r in rows]

    tier_stats = {}
    for tier in TIER_CONFIG:
        tier_seats = [s for s in seats if s["tier"] == tier]
        sold = sum(1 for s in tier_seats if s["status"] == "booked")
        tier_stats[tier] = {"sold": sold, "total": len(tier_seats)}

    grouped = {}
    for seat in seats:
        stats = tier_stats[seat["tier"]]
        seat["price"] = calculate_price(
            match["base_price"], seat["tier"], stats["sold"], stats["total"]
        )
        grouped.setdefault(seat["tier"], []).append(seat)

    return grouped, tier_stats


def get_seat(seat_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM seats WHERE id = ?", (seat_id,)).fetchone()
        return dict(row) if row else None

def book_seat(seat_id, fan_name, fan_email, price_paid):
    """Returns (booking_id, error). error is None on success."""
    with get_connection() as conn:
        seat = conn.execute("SELECT * FROM seats WHERE id = ?", (seat_id,)).fetchone()
        if seat is None:
            return None, "Seat not found."
        if seat["status"] == "booked":
            return None, "Sorry — that seat has already been booked."

        ticket_code = f"PCB-{uuid.uuid4().hex[:10].upper()}"
        booked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur = conn.execute(
            """INSERT INTO bookings (seat_id, fan_name, fan_email, price_paid, ticket_code, booked_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (seat_id, fan_name, fan_email, price_paid, ticket_code, booked_at),
        )
        conn.execute("UPDATE seats SET status = 'booked' WHERE id = ?", (seat_id,))
        return cur.lastrowid, None

if __name__ == "__main__":
    booking_id, error = book_seat(1, "Test Fan", "test@example.com", 3750)
    print("Booking ID:", booking_id, "Error:", error)

    # try booking the same seat again — should fail
    booking_id2, error2 = book_seat(1, "Another Fan", "another@example.com", 3750)
    print("Booking ID 2:", booking_id2, "Error 2:", error2)


def get_booking(booking_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT bookings.*, seats.seat_number, seats.tier, seats.match_id
            FROM bookings
            JOIN seats ON bookings.seat_id = seats.id
            WHERE bookings.id = ?
            """,
            (booking_id,),
        ).fetchone()
        return dict(row) if row else None


def get_all_bookings():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT bookings.*, seats.seat_number, seats.tier,
                   matches.team_home, matches.team_away
            FROM bookings
            JOIN seats ON bookings.seat_id = seats.id
            JOIN matches ON seats.match_id = matches.id
            ORDER BY bookings.booked_at DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_dashboard_stats():
    with get_connection() as conn:
        total_seats = conn.execute("SELECT COUNT(*) FROM seats").fetchone()[0]
        booked_seats = conn.execute(
            "SELECT COUNT(*) FROM seats WHERE status = 'booked'"
        ).fetchone()[0]
        revenue = conn.execute(
            "SELECT COALESCE(SUM(price_paid), 0) FROM bookings"
        ).fetchone()[0]

    return {
        "total_seats": total_seats,
        "booked_seats": booked_seats,
        "available_seats": total_seats - booked_seats,
        "revenue": revenue,
    }


if __name__ == "__main__":
    print("Booking #1:", get_booking(1))
    print("All bookings:", get_all_bookings())
    print("Stats:", get_dashboard_stats())


if __name__ == "__main__":
    print("Booking #1:", get_booking(1))
    print("All bookings:", get_all_bookings())
    print("Stats:", get_dashboard_stats())


if __name__ == "__main__":
    print("Booking #1:", get_booking(1))
    print("All bookings:", get_all_bookings())
    print("Stats:", get_dashboard_stats())