from sqlalchemy import select

from models import Order, Product, User


class OutOfStockError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


def create_order(session, user_id, product_id):
    with session.begin():
        user_query = select(User).where(User.id == user_id).with_for_update()
        user = session.scalar(user_query.execution_options(populate_existing=True))
        if user is None:
            raise LookupError("Пользователь не найден")
        product_query = select(Product).where(Product.id == product_id).with_for_update()
        product = session.scalar(product_query.execution_options(populate_existing=True))
        if product is None:
            raise LookupError("Товар не найден")
        price = product.price
        if product.stock <= 0:
            raise OutOfStockError("Товара нет в наличии")
        if user.balance < price:
            raise InsufficientFundsError("Недостаточно средств")
        user.balance -= price
        product.stock -= 1
        session.add(Order(user_id=user_id, product_id=product_id, amount=price))
