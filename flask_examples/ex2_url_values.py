# ============================================================
# EXAMPLE 2: READ VALUES FROM THE WEB ADDRESS
#
# Learn: path values <name>, typed values <int:...>,
#        and query parameters (?key=value).
# Run:   python ex2_url_values.py
# ============================================================

from flask import Flask, request

app = Flask(__name__)


# PATH VALUE: the part in < > changes.
# Try: /hello/Asha   /hello/Ravi
@app.route("/hello/<name>")
def hello(name):
    return f"Hello, {name}!"


# TYPED PATH VALUE: <int:...> accepts only whole numbers.
# Try: /square/5   (works)    /square/abc   (404 Not Found)
@app.route("/square/<int:number>")
def square(number):
    return f"{number} x {number} = {number * number}"


# QUERY PARAMETERS: values after ? in the address.
# Try: /price?item=Mouse&qty=3
#      /price?item=Mouse        (qty uses the default: 1)
@app.route("/price")
def price():
    item = request.args.get("item", "Pen")               # text, default "Pen"
    qty = request.args.get("qty", 1, type=int)           # whole number, default 1
    total = qty * 50
    return f"{qty} x {item} = Rs {total}"


if __name__ == "__main__":
    app.run(debug=True)
