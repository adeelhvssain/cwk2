import os
import unittest
from flask import Flask, url_for
from flask_sqlalchemy import SQLAlchemy
from app import app, db, models  # Import your Flask app and database objects
from app.forms import AddProductForm, LoginForm
from flask_login import LoginManager
from app.forms import LoginForm, SignupForm, SearchForm, AddProductForm, AddToBasketForm, OrderForm, InventoryForm
from sqlalchemy.sql.expression import func
import json
import random
import bcrypt
from datetime import datetime
from sqlalchemy.exc import IntegrityError


class OrderProduct(unittest.TestCase):

    def createApp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRD_ENABLED'] = False
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:app.db'

    def setUp(self):
        db.create_all()
        self.client = app.test_client()

        # hashpass = bcrypt.hashpw('testpassword'.encode('utf-8'), bcrypt.gensalt())
        # test_user = models.Customer(username='testing6', password=hashpass)
        # db.session.add(test_user)
        # db.session.commit()

        response = self.client.post('/login', data=dict(
            username='testing5',
            password='testpassword'
        ), follow_redirects=True)

        self.assertEqual(response.status_code, 200)

        product = models.Product(name='ps5', price=121.11, description='test', img_url='error.png', likes=0)
        db.session.add(product)
        db.session.commit()
        
    def tearDown(self):
        db.session.remove()
        db.drop_all()

    def test_index_page(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        # Check for content in the response
        # Adjust this assertion based on the actual content when there are no products
        self.assertIn(b'No products in database', response.data)

    def test_product_detail(self):
        product = models.Product.query.filter_by(name='ps5').first()
        print(product.id)
        response = self.client.post(f'/product_detail/{product.id}', data=dict(
            quantity=1
        ), follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        # Check for content in the response
        # self.assertIn(b'PlayStation 5 Console', response.data)
        # self.assertIn(b'The PS5 console unleashes new gaming possibilities', response.data)
        # self.assertIn(b'Inventory: 0', response.data)

    # def test_index_page(self):
    #     response = self.app.get('/')
    #     self.assertEqual(response.status_code, 200)
    #     # Check for content in the response
    #     # Adjust this assertion based on the actual content when there are no products
    #     self.assertIn(b'No products in database', response.data)

    # def test_add_product(self):
        
    #         # Log in as a manager
    #     self.app.post('/login', data=dict(
    #         username='Manager',
    #         password='password'
    #     ), follow_redirects=True)
    #         # Create an instance of the AddProductForm
    #     form = AddProductForm(data=dict(
    #         name='Test Product',
    #         price=19.99,
    #         description='This is a test product.',
    #         img_url='error.png',
    #         quantity=10
    #     ))

    #     # Submit the form data in the request
    #     response = self.app.post('/add_product', data=form.data, follow_redirects=True)

    #     # Check for the expected status code and content
    #     self.assertEqual(response.status_code, 200)
    #     self.assertIn(b'Added to DB successfully!', response.data)
            
    # def test_login(self):
    #     response = self.app.post('/login', data=dict(
    #         username='Manager',
    #         password='password'
    #     ), follow_redirects=True)
    #     # Check for the expected status code and content
    #     print(response.data)
    #     self.assertEqual(response.status_code, 200)
    #     self.assertIn(b'Logged in successfully!', response.data)

    # def test_product_detail(self):
    #     # Log in as a manager
    #     self.app.post('/login', data=dict(
    #         username='Manager',
    #         password='password'
    #     ), follow_redirects=True)

    #     # Create a test product
    #     product = models.Product(name='PlayStation 5 Console', price=389.99, description='The PS5 console unleashes new gaming possibilities...',
    #                             img_url='ps5.jfif')
    #     db.session.add(product)
    #     db.session.commit()

    #     # Use app context to generate URL
    #     with app.app_context():
    #         response = self.app.get(url_for('product_detail', product_id=product.id))
    #         self.assertEqual(response.status_code, 200)
    #         # Check for content in the response
    #         self.assertIn(b'PlayStation 5 Console', response.data)
    #         self.assertIn(b'The PS5 console unleashes new gaming possibilities', response.data)
    #         self.assertIn(b'Inventory: 0', response.data)

if __name__ == '__main__':
    app.run(host='localhost', port=3022)
    unittest.main()