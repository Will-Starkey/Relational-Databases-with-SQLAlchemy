# ============================================================
# Relational Databases with SQLAlchemy
# ============================================================

# Part 1: Setup
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

engine = create_engine('sqlite:///shop.db')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()


# ============================================================
# Part 2: Define Tables
# ============================================================

class User(Base):
    __tablename__ = 'users'

    id    = Column(Integer, primary_key=True)
    name  = Column(String)
    email = Column(String, unique=True)

    orders = relationship('Order', back_populates='user')

    def __repr__(self):
        return f"User(id={self.id}, name='{self.name}', email='{self.email}')"


class Product(Base):
    __tablename__ = 'products'

    id    = Column(Integer, primary_key=True)
    name  = Column(String)
    price = Column(Integer)

    orders = relationship('Order', back_populates='product')

    def __repr__(self):
        return f"Product(id={self.id}, name='{self.name}', price={self.price})"


class Order(Base):
    __tablename__ = 'orders'

    id         = Column(Integer, primary_key=True)
    user_id    = Column(Integer, ForeignKey('users.id'))
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity   = Column(Integer)
    shipped    = Column(Boolean, default=False)   # Part 6 Bonus

    user    = relationship('User',    back_populates='orders')
    product = relationship('Product', back_populates='orders')

    def __repr__(self):
        return (f"Order(id={self.id}, user_id={self.user_id}, "
                f"product_id={self.product_id}, quantity={self.quantity}, "
                f"shipped={self.shipped})")


# ============================================================
# Part 3: Create Tables
# ============================================================

Base.metadata.create_all(engine)
print("Tables created successfully.\n")


# ============================================================
# Part 4: Insert Data
# ============================================================

# Only seed if the database is empty
if not session.query(User).first():

    # --- Users ---
    user1 = User(name='Alice',   email='alice@example.com')
    user2 = User(name='Bob',     email='bob@example.com')
    session.add_all([user1, user2])

    # --- Products ---
    product1 = Product(name='Laptop',     price=999)
    product2 = Product(name='Headphones', price=149)
    product3 = Product(name='Mouse',      price=49)
    session.add_all([product1, product2, product3])

    session.commit()   # commit users & products so IDs are assigned

    # --- Orders ---
    order1 = Order(user_id=user1.id, product_id=product1.id, quantity=1, shipped=True)
    order2 = Order(user_id=user1.id, product_id=product2.id, quantity=2, shipped=False)
    order3 = Order(user_id=user2.id, product_id=product2.id, quantity=1, shipped=False)
    order4 = Order(user_id=user2.id, product_id=product3.id, quantity=3, shipped=True)
    session.add_all([order1, order2, order3, order4])

    session.commit()
    print("Sample data inserted.\n")
else:
    print("Database already contains data — skipping seed.\n")


# ============================================================
# Part 5: Queries
# ============================================================

# 5a — All users
print("=== All Users ===")
users = session.query(User).all()
for user in users:
    print(user)

# 5b — All products
print("\n=== All Products ===")
products = session.query(Product).all()
for product in products:
    print(f"  {product.name}: ${product.price}")

# 5c — All orders with user name, product name, and quantity
print("\n=== All Orders ===")
orders = session.query(Order).all()
for order in orders:
    print(f"  Order #{order.id} | "
          f"User: {order.user.name} | "
          f"Product: {order.product.name} | "
          f"Qty: {order.quantity} | "
          f"Shipped: {order.shipped}")

# 5d — Update a product's price (Laptop → $899)
print("\n=== Update Product Price ===")
laptop = session.query(Product).filter_by(name='Laptop').first()
print(f"  Before: {laptop}")
laptop.price = 899
session.commit()
print(f"  After:  {laptop}")

# 5e — Delete a user by ID (delete user with id=2)
print("\n=== Delete User (id=2) ===")
user_to_delete = session.query(User).filter_by(id=2).first()
if user_to_delete:
    # Remove related orders first to avoid foreign-key constraint issues
    session.query(Order).filter_by(user_id=user_to_delete.id).delete()
    session.delete(user_to_delete)
    session.commit()
    print(f"  Deleted: {user_to_delete}")
else:
    print("  User id=2 not found (may have been deleted in a previous run).")


# ============================================================
# Part 6: Bonus
# ============================================================

# 6a — All orders that are NOT shipped
print("\n=== Unshipped Orders ===")
unshipped = session.query(Order).filter_by(shipped=False).all()
for order in unshipped:
    print(f"  Order #{order.id} | "
          f"User: {order.user.name} | "
          f"Product: {order.product.name} | "
          f"Qty: {order.quantity}")

# 6b — Total number of orders per user
print("\n=== Orders Per User ===")
results = (
    session.query(User.name, func.count(Order.id).label('total_orders'))
    .join(Order, Order.user_id == User.id)
    .group_by(User.id)
    .all()
)
for name, total in results:
    print(f"  {name}: {total} order(s)")

print("\nDone!")
