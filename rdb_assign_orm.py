# This hands-on assignment is designed to help the user practice and manage a relational DB using Python and
# SQLAchemy ORM. The user will create a database, define tables, define relationships, and perform CRUD operations.
# The user will also learn how to use SQLAlchemy's query API to retrieve data from the database. 


#Import necessary modules from SQLAchemy
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean, select, func
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import relationship, sessionmaker

# Create an engine for SQLite database
engine = create_engine('sqlite:///shop.db')

# Create a base class for declarative models
class Base(DeclarativeBase):
    pass

Session = sessionmaker(bind=engine)
session = Session()


# Part 2 Define tables
# Create a user model
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(30), nullable=False)
    email = Column(String(100), unique=True)

# A user can have many orders so define the relationship
    orders = relationship("Order", back_populates="user")

# Create a product model
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(30), nullable=False)
    price = Column(Integer, nullable=False)

# One product can appear in many orders, define the relationship
    orders = relationship("Order", back_populates="product")

# Create an order model
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer, nullable=False)
    status = Column(Boolean, default=False)         # New status column to represent shipped or not

# Many orders can belong to one user, define the relationship
    user = relationship("User", back_populates="orders")

# Many orders can have the same product, define the relationship
    product = relationship("Product", back_populates="orders")

# Part 3 Create tables in the database
#Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

# Part 4 Add at least 2 users, 3 products, and 5 orders with different quantities to the database
# Create users
rose = User(name="Rose Smith", email="rose.smith@example.com")
john = User(name="John Doe", email="john.doe@example.com")
barry = User(name="Barry White", email="barry.white@example.com")
pam = User(name="Pam King", email="pam.king@example.com")

# Create products
book = Product(name="Book", price=10)
clock = Product(name="Clock", price=20)
lamp = Product(name="Lamp", price=15)
purse = Product(name="Purse", price=25)

# Create orders
order1 = Order(user=rose, product=clock, quantity=2, status=True)      # True means shipped, False means not shipped
order2 = Order(user=john, product=lamp, quantity=1, status=False)       
order3 = Order(user=barry, product=book, quantity=3, status=True)
order4 = Order(user=pam, product=purse, quantity=1, status=True)
order5 = Order(user=rose, product=book, quantity=2, status=False)
order6 = Order(user=barry, product=book, quantity=2, status=False)

# Add users, products, and orders to the session
session.add_all([rose, john, barry, pam, book, clock, lamp, purse, order1, order2, order3, order4, order5, order6])

# Commit the changes to the database
session.commit()

# Retrieve and print all users, products, and orders from the database
query = select(User)
users = session.execute(query).scalars().all()
print("Users:")
for user in users:
    print(user.name, user.email)

query = select(Product)
products = session.execute(query).scalars().all()
print("\nProducts:")
for product in products:
    print(product.name, f"${product.price:.2f}")

# query = select(Order)
# orders = session.execute(query).scalars().all()
# print("\nOrders:")
# for order in orders:
#     print(order.user.name, order.product.name, order.quantity, order.status)

# Update the clock's price to 25
clock_update = session.query(Product).filter_by(name="Clock").first()
if clock_update:
    clock_update.price = 25
    session.commit()

# Update the book's price to 15
book_update = session.query(Product).filter_by(name="Book").first()
if book_update:
    book_update.price = 15
    session.commit()

#Query and print updated product prices
print("Updated product prices:")
updated_products = session.query(Product).all()
for product in updated_products:
    print(product.name, f"${product.price:.2f}")

# Query all the orders that are not shipped
orders_not_shipped = session.query(Order).filter_by(status=False).all()
print("\nOrders not shipped:")
for order in orders_not_shipped:
    print(f"User: {order.user.name if order.user else 'Unknown'}, Product: {order.product.name if order.product else 'Unknown'}, Quantity: {order.quantity}, Status: {order.status}")
    
# Count the total number of orders per unique user
query = select(User, func.count(Order.id)).join(Order).group_by(User.id)
orders = session.execute(query).all()
print("\nTotal number of orders per user:")
for user, total_count in orders:
    print(f"User: {user.name}, Total Orders: {total_count}")

# Delete a user by id
user = session.get(User, 2)
if user:
    session.delete(user)
    session.commit()
    print(f"Deleted user is: {user.name}")



