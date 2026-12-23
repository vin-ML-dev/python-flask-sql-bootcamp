"""
Day 26-27: the forms of the online store, made with Flask-WTF.

Each class is one form. Each attribute is one box in the form.
Flask-WTF adds a hidden CSRF token to every form, and checks it for us.
"""

from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, EqualTo, Length, ValidationError

from form_checks import read_price, read_quantity, read_stock


def check_field(read_function, field):
    """
    Try one of our Day 24-25 checks on a field.
    Flask-WTF shows a ValidationError under the box, so we turn our ValueError into one.
    """

    try:
        read_function(field.data)
    except ValueError as problem:
        raise ValidationError(str(problem))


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


class EditProductForm(FlaskForm):
    """The "Edit product" page. There is no stock field (the Day 24 rule)."""

    name = StringField("Name", validators=[DataRequired("Product name cannot be empty.")])
    price = StringField("Price (Rs)", validators=[DataRequired("Price cannot be empty.")])
    category = StringField("Category", default="General")

    def validate_price(self, field):
        check_field(read_price, field)


class ContactForm(FlaskForm):
    """The "Add supplier" and "Add customer" pages."""

    code = StringField("Code", validators=[DataRequired("Code cannot be empty.")])
    name = StringField("Name", validators=[DataRequired("Name cannot be empty.")])
    phone = StringField("Phone", validators=[DataRequired("Phone cannot be empty.")])
    email = StringField("Email (optional)", default="")


class AddToOrderForm(FlaskForm):
    """The "Add to order" form on a product page. It has no price field."""

    quantity = StringField("Quantity", default="1", validators=[DataRequired("Quantity cannot be empty.")])

    # The route fills in the choices. Our store checks the order, so the form does not.
    order_id = SelectField("Order", default="", validate_choice=False)

    def validate_quantity(self, field):
        check_field(read_quantity, field)


class ReceiveStockForm(FlaskForm):
    """The "Receive stock" page."""

    # The route fills in the choices. Our store checks the product, so the form does not.
    code = SelectField("Product", default="", validate_choice=False)
    quantity = StringField("Quantity received", validators=[DataRequired("Quantity cannot be empty.")])

    def validate_quantity(self, field):
        check_field(read_quantity, field)


class LoginForm(FlaskForm):
    """The "Log in" page (Day 27). PasswordField hides what the user types."""

    username = StringField("Username", validators=[DataRequired("Username cannot be empty.")])
    password = PasswordField("Password", validators=[DataRequired("Password cannot be empty.")])


class SignupForm(FlaskForm):
    """The "Create account" page (Day 27)."""

    username = StringField("Username", validators=[
        DataRequired("Username cannot be empty."),
        Length(max=30, message="Username can have at most 30 characters.")
    ])
    password = PasswordField("Password (at least 8 characters)", validators=[
        DataRequired("Password cannot be empty."),
        Length(min=8, max=128, message="Password must have 8 to 128 characters.")
    ])
    password_again = PasswordField("Type the password again", validators=[
        EqualTo("password", message="The passwords are different.")
    ])


class ButtonForm(FlaskForm):
    """
    A form with only a button: "Confirm order" and "Yes, cancel the order".
    It has no boxes, but it still has the hidden CSRF token.
    """
