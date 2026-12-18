
from flask import Flask, render_template_string, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

def connect_db():
    return sqlite3.connect("expenses.db")

with connect_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            note TEXT
        )
    """)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Student Expense Tracker</title>
<style>
body {
    font-family: Arial;
    background: #eef2ff;
    margin: 0;
    padding: 25px;
}
.container {
    max-width: 850px;
    margin: auto;
    background: white;
    padding: 25px;
    border-radius: 15px;
}
h1 { color: #4338ca; text-align: center; }
input, select, button {
    padding: 12px;
    margin: 7px 0;
    width: 100%;
    box-sizing: border-box;
    border-radius: 7px;
    border: 1px solid #ccc;
}
button {
    background: #4f46e5;
    color: white;
    border: none;
    cursor: pointer;
}
.total {
    background: #dcfce7;
    padding: 15px;
    border-radius: 10px;
    text-align: center;
}
table { width: 100%; border-collapse: collapse; }
td, th {
    padding: 12px;
    border-bottom: 1px solid #ddd;
    text-align: left;
}
a { color: red; text-decoration: none; }
</style>
</head>
<body>
<div class="container">
<h1>💰 Student Expense Tracker</h1>

<div class="total">
<h2>Total Spending: ₹{{ total }}</h2>
</div>

<h3>Add New Expense</h3>
<form method="POST" action="/add">
<input type="number" name="amount" placeholder="Amount (₹)"
step="0.01" min="0.01" required>

<select name="category" required>
<option value="Food">Food</option>
<option value="Travel">Travel</option>
<option value="Education">Education</option>
<option value="Shopping">Shopping</option>
<option value="Others">Others</option>
</select>

<input type="date" name="expense_date"
value="{{ today }}" required>

<input type="text" name="note" placeholder="Expense note">

<button type="submit">Add Expense</button>
</form>

<h3>Filter by Category</h3>
<form method="GET">
<select name="category">
<option value="">All Categories</option>
{% for c in categories %}
<option value="{{ c }}" {% if selected == c %}selected{% endif %}>{{ c }}</option>
{% endfor %}
</select>
<button type="submit">Filter</button>
</form>

<h3>Category Totals</h3>
{% for category, amount in category_totals %}
<p>{{ category }} : ₹{{ amount }}</p>
{% endfor %}

<h3>Expense History</h3>
<table>
<tr>
<th>Amount</th>
<th>Category</th>
<th>Date</th>
<th>Note</th>
<th>Action</th>
</tr>
{% for e in expenses %}
<tr>
<td>₹{{ e[1] }}</td>
<td>{{ e[2] }}</td>
<td>{{ e[3] }}</td>
<td>{{ e[4] }}</td>
<td><a href="/delete/{{ e[0] }}">Delete</a></td>
</tr>
{% endfor %}
</table>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    selected = request.args.get("category", "")

    with connect_db() as db:
        all_expenses = db.execute(
            "SELECT * FROM expenses ORDER BY expense_date DESC"
        ).fetchall()

        expenses = [
            e for e in all_expenses
            if not selected or e[2] == selected
        ]

        total = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses"
        ).fetchone()[0]

        category_totals = db.execute(
            "SELECT category, SUM(amount) FROM expenses GROUP BY category"
        ).fetchall()

    return render_template_string(
        HTML,
        expenses=expenses,
        total=round(total, 2),
        category_totals=category_totals,
        categories=["Food", "Travel", "Education", "Shopping", "Others"],
        selected=selected,
        today=date.today().isoformat()
    )

@app.route("/add", methods=["POST"])
def add():
    amount = float(request.form["amount"])

    if amount <= 0:
        return "Amount must be positive!", 400

    with connect_db() as db:
        db.execute(
            "INSERT INTO expenses (amount, category, expense_date, note) VALUES (?, ?, ?, ?)",
            (
                amount,
                request.form["category"],
                request.form["expense_date"],
                request.form["note"]
            )
        )

    return redirect("/")

@app.route("/delete/<int:id>")
def delete(id):
    with connect_db() as db:
        db.execute("DELETE FROM expenses WHERE id = ?", (id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)

