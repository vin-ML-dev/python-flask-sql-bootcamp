# Day 26: Better Forms and CSRF Protection

## Today's Topics

1. What are we building today?
2. HTML review: links, tables, and forms
3. CSS review: make pages readable
4. Jinja review: show Python data, and keep escaping on
5. Flask-WTF: write a form as a Python class
6. Show the form in a template
7. Use the form in a route
8. What is CSRF?
9. How the CSRF token protects us
10. Test the forms
11. Important terms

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

**Step 3: Install the packages** (Flask, **Flask-WTF** (new today), and pytest)

```bash
pip install -r requirements.txt
```

**Step 4: Start the web app**

```bash
python web_app.py
```

```
 * Running on http://127.0.0.1:5000
```

**Step 5: Open it in the browser**

| Open | You see |
|---|---|
| http://127.0.0.1:5000 | The **online store** |
| http://127.0.0.1:5000/add-product | A form with an error under each box |
| Double-click `csrf_demo/other_site.html` | The CSRF demo (keep the store running) |

**To stop the app:** press **Ctrl + C** in the terminal.

### Which File Does What?

| File | Run it? | What it does |
|---|---|---|
| **`web_app.py`** | ✅ **Yes** | Starts the Flask web app |
| `main.py` | Only for the old menu | The terminal menu from Day 15. Do not run it together with `web_app.py` |
| The other `.py` files | ❌ No | `web_app.py` imports them |

**To run the tests:** `pytest -v` → **97 passed**

### If Something Goes Wrong

| Message | What to do |
|---|---|
| `No module named 'flask'` (or another package) | Activate `.venv`, then do Step 3 again |
| `can't open file 'web_app.py'` | You are in the wrong folder. Go to the `code` folder: `cd code` |
| `Address already in use` | The app is already running in another terminal. Stop it with **Ctrl + C** |
| The page looks old after a CSS change | Press **Ctrl + F5** |

---

## 1. What Are We Building Today?

**Project:** Inventory and Order Management System for a small store.

Our online store already has pages, tables, and forms (Days 24-25). But the forms have **two problems**:

| Problem | Today's fix |
|---|---|
| Only **one error** is shown at a time, at the top | Every box shows **its own error**, right under it |
| **Another website** can secretly send a form to our store | A secret **CSRF token** in every form |

Today, we will:
1. Review **HTML**, **CSS**, and **Jinja**.
2. Change every form to a **Flask-WTF** form.
3. Show **errors under each box**, and **redirect** after success.
4. Try a **CSRF attack** on our own store, and check that the **stock does not change**.

---

## 2. HTML Review: Links, Tables, and Forms

**HTML (HyperText Markup Language)** describes **what is on a page**.

| We need | HTML | In our store |
|---|---|---|
| A **link** | `<a href="/order-list">Orders</a>` | The menu in `base.html` |
| A **table** | `<table>`, `<tr>` (row), `<th>` (heading), `<td>` (cell) | `order_list.html` |
| A **form** | `<form method="post">` | `add_product.html` |
| A **text box** | `<input name="price">` | In every form |
| A **drop-down list** | `<select>` with `<option>` | `receive_stock.html` |

> A **link** sends **GET** (only look). A **form** with `method="post"` sends **POST** (change something).

---

## 3. CSS Review: Make Pages Readable

**CSS (Cascading Style Sheets)** describes **how the page looks**. Ours is in `static/style.css`.

Today, we add one new style, for the error under a box:

```css
.field-error { margin: 4px 0 0; color: #b3261e; font-size: 14px; }
```

| Part | Meaning |
|---|---|
| `.field-error` | Every element with `class="field-error"` |
| `margin` | The space around it |
| `color` | The text colour (red) |
| `font-size` | The text size |

---

## 4. Jinja Review: Show Python Data

| Code | Meaning |
|---|---|
| `{{ product.name }}` | **Show** a value |
| `{% for product in products %}` | **Repeat** for each item |
| `{% if product.stock == 0 %}` | Show only **if** it is true |
| `{% extends "base.html" %}` | Use the shared layout |
| `{% include "form_fields.html" %}` | Put another file **here** (**new today**) |

### Keep Automatic Escaping On

If a user types `<b>Bold</b>` as a product name, Jinja shows it as **plain text**. This is **escaping**.

> ⚠️ Never write `{{ product.name | safe }}` for text that a user typed. `safe` switches escaping **off**, and then a user can put their own code in our page.

---

## 5. Flask-WTF: Write a Form as a Python Class

**Flask-WTF** is a package for forms. Add it to `requirements.txt` and install it:

```bash
pip install -r requirements.txt
```

Each form is a **class** (Day 13). Each **attribute** is one **box**.

**`forms.py`**
```python
from flask_wtf import FlaskForm
from wtforms import SelectField, StringField
from wtforms.validators import DataRequired, ValidationError


class AddProductForm(FlaskForm):
    """The "Add product" page."""

    code = StringField("Product code", validators=[DataRequired("Product code cannot be empty.")])
    name = StringField("Name", validators=[DataRequired("Product name cannot be empty.")])
    price = StringField("Price (Rs)", validators=[DataRequired("Price cannot be empty.")])
    stock = StringField("Stock", validators=[DataRequired("Stock cannot be empty.")])
    category = StringField("Category", default="General")

    # Flask-WTF calls validate_<field name> by itself.
    def validate_price(self, field):
        check_field(read_price, field)

    def validate_stock(self, field):
        check_field(read_stock, field)
```

| Code | Meaning |
|---|---|
| `class AddProductForm(FlaskForm)` | Our form **is a** `FlaskForm`, so it gets all its features |
| `StringField("Name")` | A text box with the label **Name** |
| `SelectField("Product")` | A drop-down list |
| `DataRequired("...")` | The box cannot be empty. The text is the error message |
| `default="General"` | The value in the box at the start |
| `def validate_price(...)` | Our **own check** for the `price` box |

### Reuse Our Checks from Days 24-25

`read_price()` already exists. It raises a `ValueError`. Flask-WTF shows a **`ValidationError`**, so a small helper turns one into the other:

```python
def check_field(read_function, field):
    try:
        read_function(field.data)
    except ValueError as problem:
        raise ValidationError(str(problem))
```

> `field.data` is what the user typed. `check_field(read_price, field)` passes the function **without brackets**, like `key=get_stock` on Day 11.

### Our Forms

| Class | Used on |
|---|---|
| `AddProductForm` | `/add-product` |
| `EditProductForm` | `/edit-product/PR102` |
| `ContactForm` | `/add-supplier` and `/add-customer` |
| `AddToOrderForm` | `/shop/PR102` |
| `ReceiveStockForm` | `/receive-stock` |
| `ButtonForm` | **Confirm order** and **Yes, cancel the order** (no boxes, only the hidden token) |

---

## 6. Show the Form in a Template

Every form is shown the same way, so we write it **once**, in **`templates/form_fields.html`**:

```html
{# The hidden CSRF token #}
{{ form.hidden_tag() }}

{% for field in form if field.name != "csrf_token" %}
    {{ field.label }}
    {{ field }}

    {# The errors of this field, right under its box #}
    {% for message in field.errors %}
        <p class="field-error">{{ message }}</p>
    {% endfor %}
{% endfor %}
```

| Code | Meaning |
|---|---|
| `{{ form.hidden_tag() }}` | The hidden **CSRF token** (section 9) |
| `{{ field.label }}` | Makes `<label>Name</label>` |
| `{{ field }}` | Makes the `<input>` or `<select>`, with what the user typed |
| `field.errors` | The list of errors of this box |

Then each page is short:

```html
<form method="post">
    {% include "form_fields.html" %}

    <button class="button">Add product</button>
</form>
```

> On Day 24, `add_product.html` had 5 labels and 5 inputs. Now it has **one line**. Don't Repeat Yourself (Day 15).

---

## 7. Use the Form in a Route

```python
@app.route("/add-product", methods=["GET", "POST"])
def add_product_page():
    form = AddProductForm()
    error = None

    # True only for a POST with a good CSRF token and good values.
    if form.validate_on_submit():
        try:
            # The same add_product() as the menu and the API.
            store.products.add_product(
                form.code.data,
                form.name.data,
                read_price(form.price.data),
                read_stock(form.stock.data),
                form.category.data
            )
            store.storage.save_data()

            # Go to the new product's page.
            return redirect(url_for("product_page", code=form.code.data.strip().upper()))
        except ValueError as problem:
            error = str(problem)

    # The form remembers what the user typed, and the errors.
    return render_template("add_product.html", form=form, error=error)
```

**`form.validate_on_submit()`** does three jobs:

| Question | If the answer is no |
|---|---|
| Is this a **POST**? | Show the empty form |
| Is the **CSRF token** good? | Show the form with an error. Nothing is changed |
| Are **all the values** good? | Show the form with an error under each wrong box |

### Two Kinds of Errors

| Error | Example | Who finds it | Where it is shown |
|---|---|---|---|
| A **wrong value** | `Price must be a number.` | The **form** | Under the box |
| A **store rule** | `Product code already exists.` | Our **class** (`add_product`) | At the top |

> The browser also stops an **empty** box by itself, before it sends the form. But a program can send a request **without** a browser, so the server must **always** check too.

### Start with Values: the Edit Page

```python
form = EditProductForm(obj=product)
```

> `obj=product` fills the boxes from the object: `product.name` goes into the `name` box, and so on.

### Fill a Drop-Down List

```python
form.code.choices = []
for product in store.data.inventory.values():
    form.code.choices.append((product.code, f"{product.name} ({product.stock} in stock)"))
```

> Each choice is a **tuple** (Day 4): the **value that is sent**, and the **text that is shown**.

---

## 8. What Is CSRF?

**CSRF (Cross-Site Request Forgery)** means: **another website secretly sends a form to our app**, using **your browser**.

```
 1. You open our store in one tab.
 2. In another tab, you open a bad website. It says: "You won a prize!  [Get my prize]"
 3. The button is really a hidden form for OUR store:
        POST http://127.0.0.1:5000/receive-stock     code=PR101  quantity=1000
 4. You click it. Your browser sends the form to our store.  ❌ 1000 fake Laptops!
```

> **Think of a signed blank letter:** the bad website writes the letter, but **your** browser posts it, so it looks like it came from **you**.

### The Demo: `csrf_demo/other_site.html`

This file is the "bad website". It is only for **our own** app on **our own** computer.

| Version | What happens when you click the button |
|---|---|
| **Day 25** code | The Laptop stock goes from **10** to **1010** ❌ |
| **Day 26** code | `The CSRF token is missing.` The stock stays **10** ✅ |

---

## 9. How the CSRF Token Protects Us

A **CSRF token** is a **long, secret text** that our app puts in **its own forms**:

```html
<input id="csrf_token" name="csrf_token" type="hidden" value="IjM4ZTk0...">
```

```
 Our own page:     form + token   ──►  the token is good      ──►  ✅ accepted
 Another website:  form, no token ──►  the token is missing   ──►  ❌ rejected
```

> The other website **cannot read our pages**, so it **cannot know** the token.

### The Secret Key

Flask-WTF makes the tokens with a **secret key**:

```python
app.config["SECRET_KEY"] = "practice-key-we-change-this-on-day-27"
```

> Without a secret key, the forms give an error. This key is in our code, so it is **not really secret**. On **Day 27**, we move it to a file that Git does not upload.

### Buttons Need a Token Too

**Confirm order** has no boxes, but it **changes the stock**. So it uses `ButtonForm`, which has only the hidden token:

```python
class ButtonForm(FlaskForm):
    """A form with only a button."""
```

```python
form = ButtonForm()

if form.validate_on_submit():
    store.drafts.confirm_order(order)
```

> **GET pages need no token**, because GET only reads (Day 25).

> The **JSON API** does not use these forms. We protect it on **Day 27**, together with the login.

---

## 10. Test the Forms

Most tests send a form **without** opening the page first, so they have no token. For those tests, we switch the check **off**:

```python
web_app.app.config["WTF_CSRF_ENABLED"] = False
```

The new fixture **`csrf_client`** switches it **on** again, to test the protection:

```python
def test_form_without_a_token_changes_nothing(csrf_client):
    response = csrf_client.post("/receive-stock", data={"code": "PR101", "quantity": "5"})

    assert "The CSRF token is missing." in response.text
    assert stock_of(csrf_client, "PR101") == 10
```

> Like on Day 25: check the **message** and the **data**. A rejected action must leave the stock **unchanged**.

---

## 11. Important Terms

| Term | Simple Meaning |
|---|---|
| **Flask-WTF** | A package that makes and checks forms |
| **Form class** | A Python class that describes one form |
| **Field** | One box in a form |
| **Validator** | A check on a field, like `DataRequired` |
| **`ValidationError`** | An error that Flask-WTF shows under the box |
| **`validate_on_submit()`** | `True` for a POST with a good token and good values |
| **`form.price.data`** | What the user typed in the `price` box |
| **`{% include %}`** | Put another template file here |
| **CSRF** | Another website secretly sends a form to our app |
| **CSRF token** | A secret text in our own forms. Other websites do not know it |
| **`SECRET_KEY`** | The key that Flask uses to make the tokens |
| **Escaping** | Showing typed HTML as plain text |

---

## Today's Hands-On

1. Install the new package: `pip install -r requirements.txt`
2. Write the form classes in **`forms.py`**, and use them in `web_app.py`.
3. On **Add product**, type the price `abc` and the stock `2.5`. Look at the error under each box.
4. Add a correct product. Check that the page **redirects** to it.
5. Make an order for **99 Laptops** and confirm it. Check that the stock is **unchanged**.
6. Open **`csrf_demo/other_site.html`** and click the button. Check the message and the stock.
7. Run the tests: `pytest -v`

## Today's Git Task

Commit and push:
- ✅ The form classes (`forms.py`)
- ✅ The pages and styles (`templates/`, `static/style.css`)
- ✅ The form-handling code (`web_app.py`)
- ✅ The tests (`tests/test_csrf.py`)

```bash
git add .
git commit -m "Use Flask-WTF forms with field errors and CSRF protection"
git push
```

---

## Day 26 Summary

- **HTML** says what is on the page, **CSS** says how it looks, and **Jinja** puts our data in it.
- A **Flask-WTF** form is a **class**. Each attribute is one box, with its own checks.
- **`form.validate_on_submit()`** checks the method, the token, and all the values.
- A **wrong value** is shown under its box. A **store rule** is shown at the top.
- **CSRF**: another website sends a form to our app. A **secret token** in our own forms stops it.
- **Every** form that changes something needs a token, even one with only a button.
- A rejected action **changes nothing**.
