from sqlalchemy import select, update

from models import Order, Product, User


class OutOfStockError(Exception):
    pass


class InsufficientFundsError(Exception):
    pass


def create_order(session, user_id, product_id):
    with session.begin():
        if session.scalar(select(User.id).where(User.id == user_id)) is None:
            raise LookupError("Пользователь не найден")

        take_product = (
            update(Product)
            .where(Product.id == product_id, Product.stock > 0)
            .values(stock=Product.stock - 1)
            .returning(Product.price)
        )
        price = session.scalar(take_product)
        if price is None:
            if session.get(Product, product_id) is None:
                raise LookupError("Товар не найден")
            raise OutOfStockError("Товара нет в наличии")

        debit = (
            update(User)
            .where(User.id == user_id, User.balance >= price)
            .values(balance=User.balance - price)
            .returning(User.id)
        )
        if session.scalar(debit) is None:
            raise InsufficientFundsError("Недостаточно средств")

        session.add(Order(user_id=user_id, product_id=product_id, amount=price))
