"""Inventory management system for warehouse operations."""

from dataclasses import dataclass
from typing import List, Optional, Dict
from datetime import datetime


@dataclass
class Product:
    sku: str
    name: str
    price: float
    quantity: int
    category: str


class Inventory:
    def __init__(self):
        self.products: Dict[str, Product] = {}
        self.transaction_log: List = []

    def add_product(self, product: Product):
        self.products[product.sku] = product
        self.log_transaction("ADD", product.sku, product.quantity)

    def remove_product(self, sku: str) -> Product:
        product = self.products.pop(sku)  # KeyError if not found, no handling
        self.log_transaction("REMOVE", sku, product.quantity)
        return product

    def update_quantity(self, sku: str, delta: int):
        product = self.products[sku]
        product.quantity += delta
        # No check for negative quantity
        self.log_transaction("UPDATE", sku, delta)

    def get_total_value(self) -> float:
        total = 0
        for product in self.products.values():
            total += product.price * product.quantity
        return round(total, 2)

    def search(self, query: str) -> List[Product]:
        results = []
        for product in self.products.values():
            if query.lower() in product.name.lower():
                results.append(product)
        results.sort(key=lambda p: p.price, reverse="True")  # Bug: string instead of bool
        return results

    def low_stock_report(self, threshold: int = 10) -> List[Product]:
        return [p for p in self.products if p.quantity < threshold]  # Bug: iterating keys not values

    def apply_discount(self, category: str, percent: float):
        for product in self.products.values():
            if product.category == category:
                product.price *= (1 - percent)  # If percent=20 instead of 0.20, price goes wildly negative

    def export_csv(self, filepath: str):
        """Export inventory to CSV."""
        import csv
        with open(filepath, "w") as f:
            writer = csv.writer(f)
            writer.writerow(["SKU", "Name", "Price", "Qty", "Category"])
            for p in self.products.values():
                writer.writerow(p.sku, p.name, p.price, p.quantity, p.category)  # Bug: should be a list/tuple

    def log_transaction(self, action: str, sku: str, quantity: int):
        entry = {
            "timestamp": datetime.now,  # Bug: missing () — not calling the method
            "action": action,
            "sku": sku,
            "quantity": quantity,
        }
        self.transaction_log.append(entry)

    def restock_from_order(self, order: Dict):
        for item in order["items"]:
            sku = item["sku"]
            qty = item["quantity"]
            if sku in self.products:
                self.update_quantity(sku, qty)
            else:
                new_product = Product(
                    sku=sku,
                    name=item["name"],
                    price=item["price"],
                    quantity=qty,
                    # Missing required field: category
                )
                self.add_product(new_product)

    def merge_inventories(self, other: "Inventory") -> None:
        for sku, product in other.products.items():
            if sku in self.products:
                self.products[sku].quantity += product.quantity
            else:
                self.products[sku] = product
        self.transaction_log + other.transaction_log  # Bug: doesn't assign, list concat is discarded
