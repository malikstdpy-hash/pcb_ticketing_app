# 🏏 PCB Match Ticketing App

A fan-made demo ticketing platform for Pakistan cricket matches — live seat maps, AI-style dynamic pricing, and QR-code tickets, built end-to-end with Flask and SQLite.

> ⚠️ This is an independent demo/concept project for portfolio purposes. Not affiliated with or endorsed by the Pakistan Cricket Board.

## ✨ Features
- 🪑 **Live seat map** — seats grouped by tier (VIP / Premium / General), color-coded by availability
- 📈 **Dynamic pricing engine** — ticket prices rise automatically as a tier sells out, based on real-time demand
- 🎫 **QR-code tickets** — every booking generates a unique, scannable ticket code on the fly
- 📊 **Admin dashboard** — live stats (seats sold, revenue, availability) with animated counters, plus a full bookings table
- 🚫 **Anti-double-booking** — a seat can't be booked twice, even under near-simultaneous requests

## 🛠️ Tech Stack
- **Backend:** Python, Flask
- **Database:** SQLite3
- **QR Generation:** `qrcode` + Pillow
- **Frontend:** Jinja2 templates, hand-written CSS (custom design system, no frameworks), vanilla JS for animated counters

## 📂 Project Structure
```
pcb_ticketing_app/
├── app.py              # Flask routes
├── models.py            # All DB queries + dynamic pricing logic
├── database.py          # DB connection, schema, demo data seeding
├── templates/            # Jinja2 HTML templates
├── static/css/style.css   # Custom design system
└── requirements.txt
```

## 🚀 Getting Started
```bash
git clone https://github.com/malikstdpy-hash/pcb_ticketing_app.git
cd pcb_ticketing_app
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## 💡 How the pricing engine works
```
price = base_price × tier_multiplier × demand_multiplier
```
The demand multiplier climbs in stages as a tier fills up (e.g. 70%+ sold → 1.25x, 90%+ sold → 1.5x) — rewarding early bookers and reflecting real ticket-market behavior, without needing a trained ML model.

## 📈 Future Improvements
- [ ] User accounts + booking history
- [ ] Real payment integration (Stripe sandbox)
- [ ] ML-based fraud/bot detection on booking patterns
- [ ] Multi-match seat inventory dashboard

## 📫 Contact
Built by Abdul Malik — malikstdpy@gmail.com
