from builder import TableBuilder
from data_types import IntegerType, StringType
from database import Database
from query import JoinedTable, SimpleQuery


def main():
    db = Database("mydb")
    users = db.create_table_with_builder(
        TableBuilder("users")
        .add_column("id", IntegerType(), primary_key=True)
        .add_column("name", StringType(50), nullable=False)
        .build(db=db)
    )
    orders = db.create_table_with_builder(
        TableBuilder("orders")
        .add_column("id", IntegerType(), primary_key=True)
        .add_column("user_id", IntegerType(), nullable=False, foreign_key=("users", "id"))
        .add_column("product", StringType(100), nullable=False)
        .add_column("total", IntegerType(), nullable=False)
        .build(db=db)
    )

    user = users.insert({"id": 101, "name": "Дарина"})
    users.insert({"id": 102, "name": "Олена"})
    order = orders.insert({"id": 201, "user_id": 101, "product": "Книга", "total": 420})
    orders.insert({"id": 202, "user_id": 101, "product": "Зошит", "total": 80})
    temporary = orders.insert({"id": 203, "user_id": 102, "product": "Ручка", "total": 35})
    orders.update(order.id, {"total": 400})
    orders.delete(temporary.id)

    print("Користувач:", dict(users.read(user.id)))
    print("Замовлення від 100 грн:")
    for row in SimpleQuery(orders).where("total", ">=", 100).order_by("total", False).execute():
        print(dict(row))

    print("Покупці та їхні замовлення:")
    joined = JoinedTable(users, orders, "id", "user_id")
    for row in SimpleQuery(joined).select(["users.name", "orders.product"]).execute():
        print(dict(row))

    query = SimpleQuery(orders)
    print("Кількість замовлень:", query.aggregate("COUNT"))
    print("Сума, грн:", query.aggregate("SUM", "total"))
    print("Середня сума, грн:", query.aggregate("AVG", "total"))


if __name__ == "__main__":
    main()
