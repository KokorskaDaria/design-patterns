import unittest
from datetime import date

from builder import TableBuilder
from data_types import BooleanType, DateType, IntegerType, StringType
from database import Database
from query import JoinedTable, SimpleQuery


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        db = Database("test_db")
        self.db = db
        self.addCleanup(db.drop_table, "users")
        self.users = db.create_table_with_builder(
            TableBuilder("users")
            .add_column("id", IntegerType(), primary_key=True)
            .add_column("name", StringType(10), nullable=False)
            .add_column("active", BooleanType())
            .add_column("born", DateType())
            .build(db=db)
        )
        self.addCleanup(db.drop_table, "orders")
        self.orders = db.create_table_with_builder(
            TableBuilder("orders")
            .add_column("user_id", IntegerType(), foreign_key=("users", "id"))
            .add_column("total", IntegerType())
            .build(db=db)
        )

    def test_singleton(self):
        self.assertIs(self.db, Database("another"))
        self.assertIs(self.db.get_table("users"), self.users)

    def test_crud_and_row_ids(self):
        row = self.users.insert({"id": 50, "name": "Анна", "born": date(2007, 5, 4)})
        self.assertEqual(dict(self.users.read(row.id)), dict(row))
        updated = self.users.update(row.id, {"name": "Олена", "active": True})
        self.assertEqual(updated.id, row.id)
        self.assertEqual(updated["name"], "Олена")
        self.users.delete(row.id)
        with self.assertRaises(KeyError):
            self.users.read(row.id)
        self.assertGreater(self.users.insert({"id": 50, "name": "Анна"}).id, row.id)

    def test_primary_key_rejects_null_and_duplicates(self):
        self.users.insert({"id": 1, "name": "Анна"})
        second = self.users.insert({"id": 2, "name": "Оля"})
        with self.assertRaises(ValueError):
            self.users.insert({"id": 1, "name": "Оля"})
        with self.assertRaises(ValueError):
            self.users.insert({"name": "Оля"})
        with self.assertRaises(ValueError):
            self.users.update(second.id, {"id": 1})
        self.assertEqual(self.users.read(second.id)["id"], 2)

    def test_column_validation(self):
        for row in [
            {"id": True, "name": "Анна"},
            {"id": 1, "name": None},
            {"id": 1, "name": "a" * 11},
            {"id": 1, "name": "Анна", "active": 1},
            {"id": 1, "name": "Анна", "born": "2007-05-04"},
        ]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.users.insert(row)
        self.assertEqual(len(self.users.rows), 0)

    def test_foreign_key_schema(self):
        for target in [("missing", "id"), ("users", "missing")]:
            table = TableBuilder("invalid").add_column(
                "ref", IntegerType(), foreign_key=target
            ).build()
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.db.create_table_with_builder(table)
        self.assertNotIn("invalid", self.db.tables)

    def test_foreign_key_values_and_referenced_rows(self):
        user = self.users.insert({"id": 10, "name": "Анна"})
        with self.assertRaises(ValueError):
            self.orders.insert({"user_id": 99})
        order = self.orders.insert({"user_id": 10})
        self.orders.insert({"user_id": None})
        with self.assertRaises(ValueError):
            self.orders.update(order.id, {"user_id": 99})
        self.assertEqual(self.orders.read(order.id)["user_id"], 10)
        with self.assertRaises(ValueError):
            self.users.update(user.id, {"id": 20})
        with self.assertRaises(ValueError):
            self.users.delete(user.id)
        with self.assertRaises(ValueError):
            self.db.drop_table("users")
        self.orders.delete(order.id)
        self.users.delete(user.id)

    def test_query_join_and_aggregation(self):
        self.users.insert({"id": 10, "name": "Анна"})
        self.users.insert({"id": 20, "name": "Оля"})
        self.orders.insert({"user_id": 10, "total": 100})
        self.orders.insert({"user_id": 10, "total": 200})
        self.orders.insert({"user_id": 10, "total": None})
        self.orders.insert({"user_id": None, "total": 50})

        joined = JoinedTable(self.users, self.orders, "id", "user_id")
        query = SimpleQuery(joined).order_by("orders.total", ascending=False)
        self.assertEqual([row["orders.total"] for row in query.execute()], [200, 100, None])
        query.where("orders.total", ">", 100).select(["users.name"])
        self.assertEqual([dict(row) for row in query.execute()], [{"users.name": "Анна"}])
        totals = SimpleQuery(self.orders).where("user_id", "=", 10)
        self.assertEqual(totals.aggregate("COUNT"), 3)
        self.assertEqual(totals.aggregate("COUNT", "total"), 2)
        self.assertEqual(totals.aggregate("SUM", "total"), 300)
        self.assertEqual(totals.aggregate("AVG", "total"), 150)
        self.assertIsNone(totals.where("total", ">", 500).aggregate("AVG", "total"))
