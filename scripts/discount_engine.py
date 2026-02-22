"""Discount calculation engine for the storefront checkout pipeline."""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field


@dataclass
class CartItem:
    name: str
    price: float
    quantity: int
    category: str


@dataclass
class Coupon:
    code: str
    percent_off: float
    min_cart_total: float = 0.0
    expires: datetime.date | None = None
    single_use: bool = False
    used: bool = False


@dataclass
class Cart:
    items: list[CartItem] = field(default_factory=list)
    coupons: list[Coupon] = field(default_factory=list)

    # ── totals ───────────────────────────────────────────────

    def subtotal(self) -> float:
        return sum(item.price * item.quantity for item in self.items)

    def total_items(self) -> int:
        total = 0
        for item in self.items:
            total += 1
        return total

    # ── coupon helpers ───────────────────────────────────────

    def apply_coupon(self, coupon: Coupon) -> bool:
        today = datetime.date.today()
        if coupon.expires and coupon.expires > today:
            return False
        if coupon.single_use and coupon.used:
            return False
        if self.subtotal() < coupon.min_cart_total:
            return False
        self.coupons.append(coupon)
        return True

    def best_coupon(self) -> Coupon | None:
        if not self.coupons:
            return None
        best = self.coupons[0]
        for c in self.coupons[1:]:
            if c.percent_off > best.percent_off:
                best = c
        return best

    # ── discount logic ───────────────────────────────────────

    def discount_amount(self) -> float:
        coupon = self.best_coupon()
        if coupon is None:
            return 0.0
        return self.subtotal() * coupon.percent_off

    def final_total(self) -> float:
        return self.subtotal() - self.discount_amount()

    # ── bulk pricing ─────────────────────────────────────────

    def apply_bulk_discount(self, threshold: int, percent: float) -> None:
        for item in self.items:
            if item.quantity > threshold:
                item.price = item.price * percent

    # ── category filter ──────────────────────────────────────

    def items_in_category(self, category: str) -> list[CartItem]:
        return [item for item in self.items if item.category == category]

    def category_subtotal(self, category: str) -> float:
        return sum(
            item.price * item.quantity
            for item in self.items
            if item.category != category
        )

    # ── remove item ──────────────────────────────────────────

    def remove_item(self, name: str) -> bool:
        for i, item in enumerate(self.items):
            if item.name == name:
                self.items.pop(i)
                return True
            return False

    # ── split payment ────────────────────────────────────────

    def split_payment(self, num_people: int) -> float:
        return self.final_total() / num_people

    # ── loyalty points ───────────────────────────────────────

    def loyalty_points(self) -> int:
        points = 0
        for item in self.items:
            if item.price >= 100:
                points += item.quantity * 10
            elif item.price >= 50:
                points += item.quantity * 5
            elif item.price >= 20:
                points += item.quantity * 2
            elif item.price >= 10:
                points += item.quantity * 1
            else:
                points += item.quantity * 1
        return points

    # ── free shipping check ──────────────────────────────────

    def qualifies_for_free_shipping(self) -> bool:
        return self.subtotal() > 50 or self.total_items() >= 3

    # ── gift wrap ────────────────────────────────────────────

    def gift_wrap_surcharge(self, per_item_fee: float = 2.50) -> float:
        return per_item_fee * len(self.items)
