# ============================================================
# EXAMPLE 1: YOUR FIRST FLASK APP
#
# Learn: create an app, add routes, run the server.
# Run:   python ex1_hello.py
# Open:  http://127.0.0.1:5000
# ============================================================

from flask import Flask

# Create the Flask app.
app = Flask(__name__)


# A route connects a web address to a Python function.
# When someone opens "/", Flask runs home() and sends back what it returns.
@app.route("/")
def home():
    return "Welcome to our store!"


# A second page: http://127.0.0.1:5000/about
@app.route("/about")
def about():
    return "We sell laptops, mice, and keyboards."


# A route can return HTML too.
@app.route("/contact")
def contact():
    return "<h1>Contact Us</h1><p>Phone: 9876543210</p>"


# Start the web server. debug=True shows helpful errors
# and restarts the server when you save the file.
if __name__ == "__main__":
    app.run(debug=True)
