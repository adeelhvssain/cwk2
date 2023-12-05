from flask_wtf import FlaskForm
from wtforms import TextAreaField, StringField, PasswordField, FloatField, IntegerField
from wtforms.validators import DataRequired, Length, NumberRange

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])

class SignupForm(FlaskForm):
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    username = TextAreaField('Username', validators=[DataRequired()])  

class SearchForm(FlaskForm):
    terms = TextAreaField('Terms')

class AddProductForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    price = FloatField('Password', validators=[DataRequired(), NumberRange(
        min=0.01, max=99999.99, message='Value must be greater than \
            0 but less than 100,000')]) 
    description = StringField('Description', validators=[DataRequired()])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])

class AddToBasketForm(FlaskForm):
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])

class OrderForm(FlaskForm):
    quantity = IntegerField('Quantity')

class InventoryForm(FlaskForm):
    id = IntegerField('Product ID', validators=[DataRequired(), NumberRange(min=1)])
    quantity = IntegerField('Quantity', validators=[DataRequired(), NumberRange(min=1)])

