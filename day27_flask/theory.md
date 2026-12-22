# Day 27: Add a Login for the Store Operator

## Today's Topics

1. What are we building today?
2. Login, logout, and sessions
3. Password hashing: never save a readable password
4. Secret settings: the `.env` file
5. Create the operator's login
6. The login and logout routes
7. Protect the store: who can do what?
8. CSRF protection for every change
9. Show different links to the operator
10. Use the API from Postman with a login
11. Test the login
12. Important terms

---

## How to Run Today's Code

> **The file to run is `web_app.py`.**

**Step 1: Open the `code` folder** in VS Code, and open a terminal there.

**Step 2: Create and activate a virtual environment** (create it only the first time)

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
```

**Step 3: Install the packages** (Flask, Flask-WTF, **python-dotenv** (new today), and pytest)

```bash
pip install -r requirements.txt
```

**Step 4: Create the operator's login** (only the first time)

```bash
python create_login.py
```

Type a username and a password (at least 8 characters). You **do not see** the password while you type. This is normal.

**Step 5: Start the web app**

```bash
python web_app.py
```

```
 * Running on http://127.0.0.1:5000
```

**Step 6: Open it in the browser**

| Open | You see |
|---|---|
| http://127.0.0.1:5000 | The **online store**, as a visitor |
| http://127.0.0.1:5000/login | Log in as the operator |
| http://127.0.0.1:5000/order-list | All orders (only after login) |

**To stop the app:** press **Ctrl + C** in the terminal.

### Which File Does What?

| File | Run it? | What it does |
|---|---|---|
| **`web_app.py`** | ✅ **Yes** | Starts the Flask web app |
| `create_login.py` | Run **once**, before `web_app.py` | Creates the login of the operator |
| `main.py` | Only for the old menu | The terminal menu from Day 15. Do not run it together with `web_app.py` |
| The other `.py` files | ❌ No | `web_app.py` imports them |

**To run the tests:** `pytest -v` → **111 passed**

### If Something Goes Wrong

| Message | What to do |
|---|---|
| `No module named 'flask'` (or another package) | Activate `.venv`, then do Step 3 again |
| `can't open file 'web_app.py'` | You are in the wrong folder. Go to the `code` folder: `cd code` |
| `Address already in use` | The app is already running in another terminal. Stop it with **Ctrl + C** |
| `No login found` | Run `python create_login.py` first |
| `Wrong username or password`, and you forgot it | Run `python create_login.py` again, then restart the app |
| The page looks old after a CSS change | Press **Ctrl + F5** |

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Right now, **anyone** who opens our store can change prices, receive stock, and read customers' phone numbers. ❌

Today, we will:
1. Add a **login** for one person: the **store operator**.
2. Save the password as a **hash**, never as readable text.
3. Keep our **secrets outside Git**.
4. Let **visitors** only **look at products**. Everything else needs a **login**.
5. Protect **every change** with a **CSRF token**, in the API too.

---

## 2. Login, Logout, and Sessions

### The Problem: HTTP Forgets

Each request is **separate**. After you log in, the **next** request does not know who you are.

### The Solution: a Session

A **session** is a small amount of data that Flask **remembers** for one browser, between requests.

```
 1. POST /login   (correct password)  ──►  Flask: session["username"] = "operator"
 2. GET /order-list                   ──►  "username" is in the session  ──►  ✅ show the orders
 3. POST /logout                      ──►  Flask: session.clear()
 4. GET /order-list                   ──►  no "username"                 ──►  ❌ go to the login page
```

> **Think of a wristband at an event:** you show your ticket **once** (login) and get a wristband (session). After that, you only show the wristband. When you leave, it is cut off (logout).

`session` works like a **dictionary**:

| Code | Meaning |
|---|---|
| `session["username"] = "operator"` | Remember the user |
| `"username" in session` | Is somebody logged in? |
| `session.clear()` | Forget everything (log out) |

### Where Is the Session Kept?

In a **cookie**: a small text that the browser saves and sends back with every request.

Flask **seals** the cookie with the **`SECRET_KEY`**. If a person changes the cookie, the seal is broken, and Flask **ignores** it.

> ⚠️ The cookie is **sealed**, but it is **not hidden**. A person can read their own cookie. Never put a password in the session.

---

## 3. Password Hashing

> ⚠️ **Never save a password as readable text.** If someone sees the file, they have the password.

**Hashing** turns a password into a long text that **cannot be turned back**:

```
 "my-password"  ──►  hash  ──►  "scrypt:32768:8:1$TnZdlLRU...$bd41..."
                 ◄──  ✗  ──     (there is no way back)
```

> **Think of a fruit juice:** you can make juice from an orange, but you cannot make the orange from the juice.

```python
from werkzeug.security import check_password_hash, generate_password_hash

password_hash = generate_password_hash("my-password")

check_password_hash(password_hash, "my-password")    # True
check_password_hash(password_hash, "wrong")          # False
```

| Function | When | What it does |
|---|---|---|
| `generate_password_hash(password)` | **Once**, when we create the login | Makes the hash that we save |
| `check_password_hash(hash, password)` | At **every login** | Does this password match the hash? |

> **Werkzeug** comes with Flask. We do not install anything.

---

## 4. Secret Settings: the `.env` File

On Day 26, the secret key was **in the code**, so everyone who sees our GitHub repository sees it. ❌

Now our secrets are in a file called **`.env`**, on **our computer only**:

```
SECRET_KEY='4d54c36fcd60...'
OPERATOR_USERNAME='operator'
OPERATOR_PASSWORD_HASH='scrypt:32768:8:1$...'
```

| File | What is inside | In Git? |
|---|---|---|
| **`.env`** | The **real** secrets | ❌ **Never** (it is in `.gitignore`) |
| **`.env.example`** | Only the **names**, with empty values | ✅ Yes |

> `.env.example` shows other people **which** settings the app needs.

### Read the Settings

The package **python-dotenv** reads the file:

```python
load_dotenv(Path(__file__).parent / ".env")

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
app.config["OPERATOR_USERNAME"] = os.environ.get("OPERATOR_USERNAME")
app.config["OPERATOR_PASSWORD_HASH"] = os.environ.get("OPERATOR_PASSWORD_HASH")
```

| Code | Meaning |
|---|---|
| `load_dotenv(...)` | Read the `.env` file |
| `os.environ.get("SECRET_KEY")` | Get one setting (`None` if it is missing) |

---

## 5. Create the Operator's Login

The file **`create_login.py`** is **provided**. Run it **once**:

```bash
pip install -r requirements.txt
python create_login.py
```

```
Username (letters and numbers): operator
Password (at least 8 characters):
Type the password again:
Login created. Now run: python web_app.py
```

> You **do not see** the password while you type it. This is normal.

> **Forgot the password?** Nobody can read it from the hash. Run `create_login.py` again, and restart the app.

If there is no `.env` file, the app does not start:

```
No login found. Run this first: python create_login.py
```

---

## 6. The Login and Logout Routes

### Log In

```python
@app.route("/login", methods=["GET", "POST"])
def login_page():
    form = LoginForm()
    error = None

    if form.validate_on_submit():
        right_username = form.username.data == app.config["OPERATOR_USERNAME"]
        right_password = check_password_hash(app.config["OPERATOR_PASSWORD_HASH"], form.password.data)

        if right_username and right_password:
            # Start a new session, and remember who is logged in.
            session.clear()
            session["username"] = form.username.data

            return redirect(url_for("shop"))

        # Do not say WHICH one is wrong. That would help a person who is guessing.
        error = "Wrong username or password."

    return render_template("login.html", form=form, error=error)
```

| ✅ Good message | ❌ Bad message |
|---|---|
| `Wrong username or password.` | `Wrong password.` (now they know the username is right) |

`LoginForm` is a Day 26 form class. **`PasswordField`** hides what the user types: `••••••••`

### Log Out

```python
@app.post("/logout")
def logout_page():
    session.clear()

    return redirect(url_for("shop"))
```

> Logging out **changes** something, so it is a **POST** button, not a link (Day 25).

---

## 7. Protect the Store: Who Can Do What?

| | Visitor (not logged in) | Operator (logged in) |
|---|---|---|
| Look at the shop and products | ✅ | ✅ |
| Orders, contacts | ❌ | ✅ |
| Add, edit, receive stock, confirm, cancel | ❌ | ✅ |

> Contacts have **phone numbers**, so even **looking** at them needs a login.

### One Check for All Routes: `before_request`

We have many routes. If we write the check in each one, we will **forget** one. So we write it **once**:

```python
PUBLIC_ROUTES = ["static", "shop", "product_page", "health", "list_products", "view_product", "csrf_token"]


# Flask runs this function BEFORE every request.
# Return nothing: continue to the route. Return a response: stop here.
@app.before_request
def require_login():
    # The operator is logged in.
    if "username" in session:
        return

    # Everyone can open and send the login form.
    if request.endpoint == "login_page":
        return

    # Visitors can look (GET), but they cannot change anything (POST, PATCH).
    if request.method == "GET" and request.endpoint in PUBLIC_ROUTES:
        return

    # No such address: let Flask answer 404 or 405.
    if request.endpoint is None:
        return

    if is_page():
        return redirect(url_for("login_page"))

    return jsonify({"error": "Please log in first."}), 401
```

| Code | Meaning |
|---|---|
| `@app.before_request` | Run this function **before every route** |
| `request.endpoint` | The **name of the route function**, like `"order_page"` |
| `is_page()` | `True` for a store page (the function name ends with `_page`), `False` for the API |

```
 Request ──► require_login() ──► allowed?  ── yes ──► the route
                                    │
                                    no
                                    ├──► a page:  redirect to /login
                                    └──► the API: 401 and JSON
```

> **Closed by default.** We list only what is **public**. A new route that we forget to list is **protected**, not open.

### New Status Code

| Code | Name | Meaning |
|---|---|---|
| **401** | Unauthorized | You are not logged in |

---

## 8. CSRF Protection for Every Change

### Why Is It More Important Now?

The browser can send our **session cookie** by itself. So a form from another website could act **as the logged-in operator**.

| Check | Question |
|---|---|
| **Login** (session) | **Who** is sending this? |
| **CSRF token** | Was it sent **from our own page**? |

> We need **both**.

### One Line Protects Everything

On Day 26, each form checked its own token. The **API** was not protected. Now one line checks **every POST and PATCH**:

```python
CSRFProtect(app)
```

If the token is missing, wrong, or **too old** (1 hour), Flask runs this function:

```python
@app.errorhandler(CSRFError)
def csrf_error(error):
    if is_page():
        return render_template("csrf_error.html", message=error.description), 400

    return jsonify({"error": error.description}), 400
```

### A Second Protection: `SameSite`

```python
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
```

> This tells the browser: **do not send our cookie** with a form from **another website**.

**Try it:** log in, then open `csrf_demo/other_site.html` and click the button. The form arrives **without** the cookie, so our app thinks it is a **visitor** and shows the login page. The stock does not change, and you are **still logged in** in our store.

---

## 9. Show Different Links to the Operator

Templates can read the session:

```html
{% if session.username %}
    <a href="{{ url_for('order_list_page') }}">Orders</a>
    ...
    <form method="post" action="{{ url_for('logout_page') }}">
        <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
        <button class="logout">Log out ({{ session.username }})</button>
    </form>
{% else %}
    <a href="{{ url_for('login_page') }}">Log in</a>
{% endif %}
```

> The **Log out** button is on every page, and it has no form class. So we write its token by hand with `csrf_token()`.

> **Hiding a link is not protection** (Day 25). A visitor can still type the address. **`require_login()`** is the real protection.

---

## 10. Use the API from Postman with a Login

Postman keeps cookies like a browser, but it must **ask** for the CSRF token.

| Step | Request | What to send | Result |
|---|---|---|---|
| 1 | `GET /csrf-token` | | Copy the token |
| 2 | `POST /login` | Body → **x-www-form-urlencoded**: `username`, `password`, `csrf_token` | You are logged in (Postman shows the shop page) |
| 3 | `GET /csrf-token` | | Copy the **new** token |
| 4 | `POST /stock-receipts` | Header **`X-CSRFToken`**: the new token. Body → raw → JSON | 200 OK |

> **Why a new token?** Login starts a **new session**, so the old token does not work any more.

> Reading products (`GET /products`) needs no login and no token.

The full steps are in **`api_requests.md`**.

---

## 11. Test the Login

| Fixture | Who is it? |
|---|---|
| `visitor` | **Not** logged in |
| `client` | The operator, **already logged in** (so the older tests still work) |
| `csrf_client` | Logged in, with the CSRF check **on** |

The tests use a **practice login**, never the real one from `.env`.

### Signed-Out Access

```python
def test_visitor_cannot_change_stock(visitor):
    visitor.post("/receive-stock", data={"code": "PR101", "quantity": "5"})
    visitor.post("/stock-receipts", json={"code": "PR101", "quantity": 5})

    assert stock_of(visitor, "PR101") == 10
```

### Test Every Route at Once

`test_every_other_route_needs_a_login` goes through **all** the routes of the app, and checks that a visitor is stopped.

> If someone adds a new public route by mistake, this test helps to find it.

### What the Tests Check

| Situation | Expected |
|---|---|
| A visitor opens `/order-list` | Redirect to `/login` |
| A visitor calls `GET /orders` | **401** |
| Wrong password or username | `Wrong username or password.` |
| Logged in, but **no CSRF token** | **400**, and the stock is unchanged |
| Logged in, with a token | The whole order workflow works |

---

## 12. Important Terms

| Term | Simple Meaning |
|---|---|
| **Login / Logout** | Prove who you are / stop being logged in |
| **Session** | Data that Flask remembers for one browser |
| **Cookie** | A small text that the browser saves and sends back |
| **Hash** | A text made from a password. It cannot be turned back |
| **`generate_password_hash()`** | Makes a hash |
| **`check_password_hash()`** | Checks a password against a hash |
| **`.env`** | A file with our real secrets. Never in Git |
| **`.env.example`** | The names of the settings, without real values |
| **Environment variable** | A setting outside the code, read with `os.environ.get()` |
| **`@app.before_request`** | Runs a function before every request |
| **`request.endpoint`** | The name of the route function |
| **401 Unauthorized** | You are not logged in |
| **`CSRFProtect(app)`** | Checks the token of every POST and PATCH |
| **Closed by default** | Everything is protected, except what we list as public |

---

## Today's Hands-On

1. Install the new package: `pip install -r requirements.txt`
2. Try `python web_app.py` **before** creating a login. Read the message.
3. Run **`python create_login.py`**. Open `.env`: can you see your password?
4. As a **visitor**, open `/order-list`. Where do you go?
5. Try a **wrong password**.
6. Log in, make an order, **confirm** it, and **cancel** it. Check the stock.
7. Open **`csrf_demo/other_site.html`** while you are logged in. Check the stock.
8. **Log out**, and try `/contacts`.
9. In **Postman**, log in and receive stock. Then try it **without** the `X-CSRFToken` header.
10. Run the tests: `pytest -v`

## Today's Git Task

First, check that the secrets are **not** in the list:

```bash
git status
```

> ⚠️ You must see **`.env.example`**, but **not** `.env`. If you see `.env`, stop, and check `.gitignore`.

Commit and push:
- ✅ The login (`web_app.py`, `forms.py`, `create_login.py`, `templates/`)
- ✅ The tests (`tests/test_login.py`)
- ✅ The example settings (`.env.example`, `.gitignore`)

Do **not** push:
- ❌ `.env`

```bash
git add .
git commit -m "Add operator login, protected routes, and secret settings"
git push
```

---

## Day 27 Summary

- A **session** remembers who is logged in. Flask **seals** it with the `SECRET_KEY`.
- Save a **hash** of the password, never the password.
- Real secrets go in **`.env`**, which is never in Git. **`.env.example`** shows only the names.
- **`@app.before_request`** checks the login once, for every route. Everything is **closed by default**.
- The **login** says **who** is asking. The **CSRF token** says the request came **from our own page**. We need both.
- A page sends a visitor to **`/login`**. The API answers **401**.
- **Hiding a link is not protection.** The server must check.
