# Flask Templates Explained (Jinja)

This guide explains the special code inside the HTML files in the `templates` folder,
like `{{ product.name }}`, `{% for %}`, and `{% if %}`.

---

## 1. What Is a Template?

A **template** is an **HTML file with blanks**. Flask **fills the blanks** with Python data, then sends the finished HTML to the browser.

> **Think of a certificate form:** the design is printed once, with blank spaces for the **name** and the **date**.
> You fill in the blanks for each person. The template is the form; Python fills the blanks.

The language used inside templates is called **Jinja**. It comes with Flask.

```
 Python data  +  template (HTML with blanks)  ──►  Jinja fills the blanks  ──►  finished HTML  ──►  browser
```

> The **browser never sees** `{{ }}` or `{% %}`. It only sees the **finished HTML**.

---

## 2. Send Data from Python to the Template

In **`ex4_templates.py`**:

```python
products = [
    {"code": "PR101", "name": "Laptop", "price": 55000, "stock": 10},
    {"code": "PR102", "name": "Mouse", "price": 500, "stock": 0},
    {"code": "PR103", "name": "Keyboard", "price": 1200, "stock": 30},
]


@app.route("/products")
def product_list():
    return render_template("product_list.html", store_name="Our Store", products=products)
```

| Code | Meaning |
|---|---|
| `render_template(...)` | Fill the template and return the finished HTML |
| `"product_list.html"` | The template file, inside the **`templates`** folder |
| `store_name="Our Store"` | Inside the template, the name **`store_name`** means `"Our Store"` |
| `products=products` | Inside the template, the name **`products`** means our Python list |

> The name **on the left** of `=` is the name used **in the template**.

---

## 3. The Three Kinds of Brackets

| Brackets | Name | What it does | Example |
|---|---|---|---|
| `{{ ... }}` | **Expression** | **Shows** a value on the page | `{{ product.name }}` |
| `{% ... %}` | **Statement** | **Does** something: a loop or a condition | `{% for product in products %}` |
| `{# ... #}` | **Comment** | A **note** for people. Not shown, not sent to the browser | `{# repeats the row #}` |

> **Easy way to remember:**
> `{{ }}` = **show** it. `{% %}` = **do** it. `{# #}` = **ignore** it.

---

## 4. `{{ }}`: Show a Value

```html
<h1>{{ store_name }}: Products</h1>
```

**The browser receives:**
```html
<h1>Our Store: Products</h1>
```

### Read Values from a Dictionary with a Dot

Each product is a **dictionary**. In a template, you can use a **dot** to read a key:

| In the template | Same as in Python | Result |
|---|---|---|
| `{{ product.code }}` | `product["code"]` | `PR101` |
| `{{ product.name }}` | `product["name"]` | `Laptop` |
| `{{ product.price }}` | `product["price"]` | `55000` |

> The dot also works for **objects**: `{{ product.name }}` reads the `name` attribute of a `Product` object.

### Mix Text and Values

```html
<td>Rs {{ product.price }}</td>
```

**The browser receives:**
```html
<td>Rs 55000</td>
```

---

## 5. `{% for %}`: Repeat for Each Item

```html
{% for product in products %}
<tr>
    <td>{{ product.code }}</td>
    <td>{{ product.name }}</td>
</tr>
{% endfor %}
```

This works like a Python `for` loop (Day 6):

| Python | Jinja template |
|---|---|
| `for product in products:` | `{% for product in products %}` |
| The code inside is **indented** | The code inside is between **`{% for %}`** and **`{% endfor %}`** |

> ⚠️ In a template, **indentation does not matter**. Every `{% for %}` **must** end with **`{% endfor %}`**.

### What Happens

Our list has **3 products**, so the row is **repeated 3 times**:

| Round | `product` is | Row made |
|---|---|---|
| 1 | Laptop | `<tr><td>PR101</td><td>Laptop</td></tr>` |
| 2 | Mouse | `<tr><td>PR102</td><td>Mouse</td></tr>` |
| 3 | Keyboard | `<tr><td>PR103</td><td>Keyboard</td></tr>` |

> We write the row **once**. Jinja makes it **3 times**. With 100 products, it makes 100 rows.

---

## 6. `{% if %}`: Show Different Things

```html
{% if product.stock == 0 %}
    <td class="out">Out of stock</td>
{% else %}
    <td>{{ product.stock }}</td>
{% endif %}
```

This works like a Python `if` (Day 3):

| Python | Jinja template |
|---|---|
| `if product["stock"] == 0:` | `{% if product.stock == 0 %}` |
| `else:` | `{% else %}` |
| (indentation ends) | `{% endif %}` |

| Product | `stock` | Shown in the Stock column |
|---|---|---|
| Laptop | 10 | `10` |
| Mouse | 0 | `Out of stock` (in red) |
| Keyboard | 30 | `30` |

> Every `{% if %}` **must** end with **`{% endif %}`**.

### `elif` Works Too

```html
{% if product.stock == 0 %}
    Out of stock
{% elif product.stock <= 10 %}
    Low stock
{% else %}
    In stock
{% endif %}
```

### Check If Something Has a Value

In **`add_product.html`** (example 5):

```html
{% if error %}
    <p style="color: red;">{{ error }}</p>
{% endif %}
```

> `{% if error %}` means: **if there is an error message**. If `error` is `None` or empty, nothing is shown.

---

## 7. `url_for`: Build a Link to a Route

```html
<a href="{{ url_for('product_detail', code=product.code) }}">{{ product.name }}</a>
```

**`url_for`** builds the **web address** of a route, using the **function name**.

In `ex4_templates.py`, the route is:

```python
@app.route("/products/<code>")
def product_detail(code):
    ...
```

| Part | Meaning |
|---|---|
| `url_for('product_detail', ...)` | "Give me the address of the **`product_detail`** function" |
| `code=product.code` | Fill the `<code>` part of the address |
| Result for the Laptop | `/products/PR101` |

**The browser receives:**
```html
<a href="/products/PR101">Laptop</a>
```

> **Why not type `/products/PR101` ourselves?** If we ever change the route's address, `url_for` updates **every link automatically**.

A link **without** a value:

```html
<a href="{{ url_for('product_list') }}">← Back to all products</a>
```

→ `<a href="/products">← Back to all products</a>`

---

## 8. Filters: Change a Value with `|`

A **filter** changes a value before it is shown. Write it after a **`|`** (the "pipe" symbol).

```html
<p>Total products: {{ products | length }}</p>
```

→ `<p>Total products: 3</p>`

| Filter | Like in Python | Example | Result |
|---|---|---|---|
| `length` | `len()` | `{{ products \| length }}` | `3` |
| `upper` | `.upper()` | `{{ "mouse" \| upper }}` | `MOUSE` |
| `lower` | `.lower()` | `{{ "MOUSE" \| lower }}` | `mouse` |
| `title` | `.title()` | `{{ "usb cable" \| title }}` | `Usb Cable` |
| `default` | a default value | `{{ email \| default("No email") }}` | `No email` (if `email` is missing) |

---

## 9. `{# #}`: Comments

```html
{# url_for builds the link to the product_detail route #}
```

A Jinja comment is a **note for people**. It is **removed** before the page is sent.

> ⚠️ **Don't use HTML comments `<!-- -->` to explain Jinja code.**
> Jinja still **reads** `{{ }}` and `{% %}` inside HTML comments, so this **crashes** the page:
> ```html
> <!-- {% for %} repeats the row -->     ❌ Jinja tries to run {% for %}
> {# {% for %} repeats the row #}        ✅ Jinja ignores everything inside
> ```

> **Check it:** open the page, right-click → **View Page Source**. The `{# #}` comments are not there.

---

## 10. The Whole Example, Step by Step

**The template** (`templates/product_list.html`):

```html
{% for product in products %}
<tr>
    <td>{{ product.code }}</td>
    <td><a href="{{ url_for('product_detail', code=product.code) }}">{{ product.name }}</a></td>
    <td>Rs {{ product.price }}</td>

    {% if product.stock == 0 %}
        <td class="out">Out of stock</td>
    {% else %}
        <td>{{ product.stock }}</td>
    {% endif %}
</tr>
{% endfor %}
```

**The browser receives** (the real output):

```html
<tr>
    <td>PR101</td>
    <td><a href="/products/PR101">Laptop</a></td>
    <td>Rs 55000</td>
    <td>10</td>
</tr>
<tr>
    <td>PR102</td>
    <td><a href="/products/PR102">Mouse</a></td>
    <td>Rs 500</td>
    <td class="out">Out of stock</td>
</tr>
<tr>
    <td>PR103</td>
    <td><a href="/products/PR103">Keyboard</a></td>
    <td>Rs 1200</td>
    <td>30</td>
</tr>
```

| Line in the template | What Jinja did |
|---|---|
| `{% for product in products %}` | Repeated the row **3 times**, once per product |
| `{{ product.code }}` | Showed `PR101`, `PR102`, `PR103` |
| `{{ url_for('product_detail', code=product.code) }}` | Built `/products/PR101`, and so on |
| `{% if product.stock == 0 %}` | Mouse has stock 0, so it showed **Out of stock** |
| `{% else %}` | Laptop and Keyboard showed their stock number |
| `{% endif %}` and `{% endfor %}` | Ended the condition and the loop (they are **not** in the output) |

---

## 11. Similar Things in Example 5 (`add_product.html`)

### A Form That Sends Data

```html
<form method="post">
    <p>Name: <input type="text" name="name"></p>
    <p>Price: <input type="text" name="price"></p>
    <button type="submit">Add</button>
</form>
```

| HTML | Meaning |
|---|---|
| `<form method="post">` | When submitted, send a **POST** request to the same address |
| `<input ... name="name">` | A text box. Its value is sent with the name **`name`** |
| `<input ... name="price">` | A text box. Its value is sent with the name **`price`** |
| `<button type="submit">` | The button that sends the form |

In Python, the values are read with:

```python
name = request.form.get("name", "").strip()
price = request.form.get("price", "").strip()
```

> The **`name="..."`** in the HTML must match the name in **`request.form.get("...")`**.

> Form values are **always text**. `"500"` must be turned into a number with `int("500")` before saving.

### Show a Table, or a Message If It Is Empty

```html
{% if products %}
    <table border="1" cellpadding="6">
        <tr><th>Name</th><th>Price</th></tr>
        {% for product in products %}
            <tr>
                <td>{{ product.name }}</td>
                <td>Rs {{ product.price }}</td>
            </tr>
        {% endfor %}
    </table>
{% else %}
    <p>No products yet.</p>
{% endif %}
```

| Part | Meaning |
|---|---|
| `{% if products %}` | **If** the list has products: show the table |
| `{% for product in products %}` | One row for each saved product |
| `{% else %}` | **If** the list is empty: show "No products yet." |

> An `if` **around** a `for` is a common pattern: a table when there is data, a friendly message when there is none.

### Where the Products Come From

The products are saved in **`products.json`** (Day 10). Each time the page opens, Python **reads** the file and sends the list to the template:

```python
products = load_products()
...
return render_template("add_product.html", products=products, error=error)
```

```
 products.json  ──►  load_products()  ──►  render_template(..., products=products)  ──►  the table
```

---

## 12. Jinja Keeps Pages Safe (Automatic Escaping)

What if a user types HTML code as a product name, like `<b>Bold</b>`?

Jinja **does not run it as HTML**. It shows it as **plain text**:

| User typed | The page shows |
|---|---|
| `<b>Bold</b>` | `<b>Bold</b>` (as text, **not** bold) |

> This is called **automatic escaping**. It stops people from adding their own HTML or JavaScript to our pages.
> **Keep it on.** Flask turns it on for `.html` templates automatically.

---

## 13. Common Mistakes

| Mistake | Problem | Fix |
|---|---|---|
| Forgot `{% endfor %}` or `{% endif %}` | Error: the template cannot be read | Every `for` and `if` needs its **end** |
| `{{ for product in products }}` | Wrong brackets | Loops and conditions use **`{% %}`** |
| `{% product.name %}` | Wrong brackets | Showing a value uses **`{{ }}`** |
| `<!-- {% for %} -->` | Jinja still runs it | Use **`{# #}`** for comments |
| `render_template("product_list.html")` without sending `products=` | The table is empty | Send every value the template uses |
| The template is not in a folder called **`templates`** | Error: `TemplateNotFound` | Put HTML files in **`templates/`**, next to the `.py` file |
| `url_for('product_details')` (wrong function name) | Error: could not build the URL | Use the **function name** of the route, exactly |

---

## 14. Quick Reference

| You want to... | Write |
|---|---|
| Show a value | `{{ store_name }}` |
| Show a field of a product | `{{ product.name }}` |
| Repeat for each item | `{% for product in products %}` ... `{% endfor %}` |
| Show something only if true | `{% if product.stock == 0 %}` ... `{% endif %}` |
| Choose between two things | `{% if ... %}` ... `{% else %}` ... `{% endif %}` |
| Choose between more things | `{% if ... %}` ... `{% elif ... %}` ... `{% else %}` ... `{% endif %}` |
| Link to a route | `{{ url_for('product_list') }}` |
| Link to a route with a value | `{{ url_for('product_detail', code=product.code) }}` |
| Count items | `{{ products \| length }}` |
| Write a note | `{# my note #}` |
| A table, or a message if empty | `{% if products %}` ... `{% for %}` ... `{% endfor %}` ... `{% else %}` ... `{% endif %}` |
