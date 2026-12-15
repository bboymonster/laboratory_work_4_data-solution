from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from db import SessionLocal
from models import User


def main():
    balance_query = select(User.balance).where(User.id == 1)
    with SessionLocal() as session:
        before = session.scalar(balance_query)
    if before is None:
        raise RuntimeError("Сначала запустите setup.py")

    try:
        with SessionLocal.begin() as session:
            session.execute(update(User).where(User.id == 1).values(balance=-1))
            raise RuntimeError("База разрешила отрицательный баланс")
    except IntegrityError as error:
        if error.orig.diag.constraint_name != "ck_users_balance_nonnegative":
            raise

    with SessionLocal() as session:
        after = session.scalar(balance_query)
    if before != after:
        raise RuntimeError("Баланс изменился после отката")
    print(f"База отклонила баланс -1. До и после отката: {after:.2f}")


if __name__ == "__main__":
    main()
