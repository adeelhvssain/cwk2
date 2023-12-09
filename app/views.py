from app import app, models, db
from flask import render_template, flash, request, redirect, url_for
from flask_login import LoginManager, login_user
from flask_login import logout_user, UserMixin, current_user
from .forms import LoginForm, SignupForm, SearchForm
from .forms import AddProductForm, AddToBasketForm, OrderForm, InventoryForm
import json
import random
import bcrypt
from datetime import datetime


app.config['SECRET_KEY'] = 'your_secret_key'

login_manager = LoginManager()
login_manager.init_app(app)


def is_logged():
    if current_user.is_authenticated:
        return True
    return False


class User(UserMixin):
    def __init__(self, username):
        self.username = username

    def get_id(self):
        return self.username


@login_manager.user_loader
def load_user(user_id):
    return models.Customer.query.filter_by(username=user_id).first()


@app.route('/', methods=['GET', 'POST'])
def index():
    logged = is_logged()
    home = True
    form = SearchForm()
    is_manager = False
    results = []
    found = True
    likes = []

    # Search bar db query
    if form.validate_on_submit():
        results = models.Product.query.filter(
            models.Product.name.ilike(f'%{form.terms.data}%')).all()
        if results == []:
            found = False

    total_products = models.Product.query.count()

    if total_products != 0:
        # try catch used in all db queries as a failsafe
        try:
            products = models.Product.query.all()
        except Exception as e:
            flash(f"Error: {e}")

        for product in products:
            like = models.Like.query.filter_by(
                product_id=product.id
            ).first()
        likes.append(True) if like else likes.append(False)

        if logged:
            customer = models.Customer.query.filter_by(
                username=current_user.username).first()
            # manager has ID 0
            if customer.id == 0:
                is_manager = True

    if request.method == 'POST':
        # Check if the basket button was pressed
        if 'basket_button' in request.form:
            return redirect(url_for('basket', customer_id=customer.id))

    return render_template('index.html', form=form, logged=logged,
                           products=products, results=results,
                           is_manager=is_manager, home=home,
                           found=found, likes=likes)


@app.route('/login', methods=['GET', 'POST'])
def login():
    logged = is_logged()
    form = LoginForm()

    # if login button is clicked
    if form.validate_on_submit():
        try:
            user = models.Customer.query.filter_by(
                username=form.username.data).first()

            # hashes the password input and compares to db
            if user and bcrypt.checkpw(
                    form.password.data.encode('utf-8'), user.password):
                user_obj = User(user.username)
                login_user(user_obj)
                flash("Logged in successfully!")
                return redirect(url_for('index'))
            else:
                flash("Incorrect username or password")
        except Exception as e:
            flash(f"Error: {e}")

    return render_template('login.html', form=form, logged=logged,
                           title="Login | GZ")


@app.route('/logout')
def logout():
    flash('Logged out successfully')
    logout_user()
    return redirect(url_for('index'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    logged = is_logged()
    form = SignupForm()

    if form.validate_on_submit():
        try:
            if models.Customer.query.filter_by(
                    username=form.username.data).first():
                flash("Username exists, try a different name")
                return render_template('signup.html', form=form, logged=logged)

            # hashing of password and assigning ID to new customer
            num_ids = models.Customer.query.count()
            hashed_password = bcrypt.hashpw(
                form.password.data.encode('utf-8'), bcrypt.gensalt())
            new_user = models.Customer(id=num_ids+1,
                                       username=form.username.data,
                                       password=hashed_password)
            db.session.add(new_user)
            db.session.commit()
            flash("Signed up!")
            user_obj = User(new_user.username)
            login_user(user_obj)

            return redirect(url_for('index'))
        except Exception as e:
            flash(f"Error: {e}")

    return render_template('signup.html', form=form, logged=logged,
                           title="Sign Up | GZ")


@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    logged = is_logged()
    form = AddProductForm()

    # when "ADD" button is clicked
    if form.validate_on_submit():
        try:
            num_ids = models.Product.query.count()
            new_product = models.Product(id=num_ids+1, name=form.name.data,
                                         price=form.price.data,
                                         description=form.description.data,
                                         img_url='error.png')
            db.session.add(new_product)
            db.session.commit()

            quantity = models.Inventory(product_id=new_product.id,
                                        quantity=form.quantity.data)
            db.session.add(quantity)
            db.session.commit()

            flash("Added to DB successfully!")

            return redirect(url_for('index'))
        except Exception as e:
            flash(f"Error occurred. Please check your inputs and \
                  try again. Error: {e}")

    return render_template('add_product.html', form=form,
                           logged=logged, title="Add Product | GZ")


@app.route('/product/<int:product_id>', methods=['GET', 'POST'])
def product_detail(product_id):
    logged = is_logged()
    form = AddToBasketForm()

    # Retrieve the product details based on the provided product_id
    product = models.Product.query.get(product_id)
    inventory = models.Inventory.query.get(product_id)

    # in the event no corresponding inventory found
    if inventory:
        stock = inventory.quantity
    else:
        stock = 0

    # when "Add to basket" is clicked
    if form.validate_on_submit():
        try:
            logged_in_customer = models.Customer.query.filter_by(
                username=current_user.username).first()
            existing_basket_item = models.Basket.query.filter_by(
                customer_id=logged_in_customer.id,
                product_id=product.id
                ).first()

            if existing_basket_item:
                if form.quantity.data <= inventory.quantity:
                    # Update quantity if the item is already in the basket
                    existing_basket_item.quantity = form.quantity.data
                    db.session.commit()
                    flash('Updated basket!')

                    return redirect(url_for('basket',
                                            customer_id=logged_in_customer.id))
            else:
                # assigning unique random ID for basket
                while True:
                    random_id = random.randint(10000, 99999)
                    if not models.Basket.query.filter_by(id=random_id).first():
                        break

                item = models.Basket(id=random_id,
                                     customer_id=logged_in_customer.id,
                                     product_id=product_id,
                                     quantity=form.quantity.data)

                if item.quantity <= inventory.quantity:
                    db.session.add(item)
                    db.session.commit()
                    flash('Added to basket!')

                    return redirect(url_for('basket',
                                            customer_id=logged_in_customer.id))

            flash('Not enough stock to meet your demand')
        except Exception as e:
            flash(f"Error occurred. Please check your inputs and try again.\
                  Error: {e}")

    return render_template('product_detail.html', product=product, stock=stock,
                           form=form, logged=logged,
                           title=(product.name + " | GZ"))


@app.route('/basket/<int:customer_id>', methods=['GET', 'POST'])
def basket(customer_id):
    logged = is_logged()
    form = OrderForm()
    basket = models.Basket.query.filter_by(customer_id=customer_id).all()
    products = []
    quantities = []
    total = 0

    for item in basket:
        product = models.Product.query.filter_by(id=item.product_id).first()
        total += product.price * item.quantity
        quantities.append(item.quantity)

        if product:
            products.append(product)

    if request.method == 'POST':
        # Check if the order button was pressed
        if 'order_button' in request.form:
            try:
                # Create a new order
                num_ids = models.Order.query.count()
                new_order = models.Order(id=num_ids+1, customer_id=customer_id,
                                         order_date=datetime.utcnow())
                db.session.add(new_order)
                db.session.commit()

                # Retrieve the customer's basket items
                basket_items = models.Basket.query.filter_by(
                    customer_id=customer_id).all()

                # Create corresponding OrderDetail records
                for item in basket_items:
                    num_ids = models.OrderDetail.query.count()
                    order_detail = models.OrderDetail(
                        id=num_ids+1,
                        order_id=new_order.id,
                        product_id=item.product_id,
                        quantity=item.quantity
                    )
                    db.session.add(order_detail)

                # Update the inventory
                for item in basket_items:
                    inventory_item = models.Inventory.query.filter_by(
                        product_id=item.product_id).first()
                    if inventory_item:
                        inventory_item.quantity -= item.quantity
                    db.session.delete(item)
                    db.session.commit()

                # Commit changes to db
                db.session.commit()
                flash('Order made!')

                return redirect(url_for('index'))
            except Exception as e:
                flash(f"Error occurred: {e}")

    return render_template('basket.html', customer_id=customer_id,
                           basket=basket, products=products,
                           quantities=quantities, total=total, form=form,
                           logged=logged, title="Basket | GZ")


@app.route('/orders', methods=['GET'])
def orders():
    orders = models.Order.query.all()

    return render_template('orders.html', orders=orders, logged=True,
                           is_manager=True, title="All Orders | GZ")


@app.route('/customer_orders', methods=['GET'])
def customer_orders():
    form = SearchForm()
    logged = is_logged()
    is_manager = False
    products = []

    if logged:
        customer = models.Customer.query.filter_by(
            username=current_user.username).first()
        if customer.id == 0:
            is_manager = True
        orders = models.Order.query.filter_by(customer_id=customer.id).all()
    else:
        orders = None
    # Step 2: Pass the orders to the template
    return render_template('customer_orders.html', orders=orders,
                           logged=logged, home=False, form=form,
                           is_manager=is_manager,
                           title="Your Orders | GZ")


@app.route('/order_details/<int:order_id>', methods=['GET'])
def order_details(order_id):
    # Query the OrderDetail table based on the provided order_id
    order_details = models.OrderDetail.query.filter_by(order_id=order_id).all()

    return render_template('order_details.html', order_details=order_details)


@app.route('/inventory', methods=['GET', 'POST'])
def inventory():
    form = InventoryForm()

    # when "Update inventory" is clicked
    if form.validate_on_submit():
        try:
            # locate product using inputted ID
            product = models.Inventory.query.filter_by(
                product_id=form.id.data).first()
            if product:
                product.quantity = form.quantity.data
                db.session.commit()
                flash('Added stock to inventory!')
            else:
                flash("There is no product matching the ID provided.")
        except Exception as e:
            flash(f"Error occurred. Please check your inputs and try again. \
                  Error: {e}")

    return render_template('inventory.html', form=form, logged=True,
                           is_manager=True, title="Inventory | GZ")


@app.route('/remove_item/<int:customer_id>/<int:product_id>',
           methods=['GET', 'POST'])
def remove_item(customer_id, product_id):
    item = models.Basket.query.filter_by(customer_id=customer_id,
                                         product_id=product_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        flash('Removed from basket!')

    return redirect(url_for('basket', customer_id=customer_id))


@app.route('/whats_hot', methods=['GET', 'POST'])
def whats_hot():
    form = SearchForm()
    logged = is_logged()
    is_manager = False

    if logged:
        customer = models.Customer.query.filter_by(
            username=current_user.username).first()
        if customer.id == 0:
            is_manager = True

    try:
        # array of products sorted by most likes
        products = models.Product.query.order_by(
            models.Product.likes.desc()).all()
    except Exception as e:
        flash(f"Error: {e}")

    return render_template('whats_hot.html', products=products, logged=logged,
                           home=False, form=form, is_manager=is_manager,
                           title="What's Hot | GZ")


@app.route('/vote', methods=['POST'])
def vote():
    data = json.loads(request.data)
    product_id = int(data.get('product_id'))
    product = models.Product.query.get(product_id)
    logged = is_logged()

    if logged:
        # db check to see if user has liked this product
        customer = models.Customer.query.filter_by(
            username=current_user.username).first()
        like = models.Like.query.filter_by(customer_id=customer.id,
                                           product_id=product_id).first()
        product = models.Product.query.get(product_id)

        if like:
            # If the like already exists, delete it and decrement likes
            db.session.delete(like)
            product.likes -= 1
            db.session.commit()
        else:
            # If the like doesn't exist, create it and increment likes
            while True:
                random_id = random.randint(10000, 99999)
                if not models.Like.query.filter_by(id=random_id).first():
                    break
            new_like = models.Like(id=random_id, customer_id=customer.id,
                                product_id=product_id)
            db.session.add(new_like)
            product.likes += 1
            db.session.commit()

    return json.dumps({'status': 'OK', 'likes': product.likes})
