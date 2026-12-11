import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("restaurant")

DATA = Path(__file__).with_name("orders.json")

MENU = [
    {"id": "margherita", "name": "Margherita pizza", "price": 12},
    {"id": "pasta", "name": "Pasta alfredo", "price": 14},
    {"id": "salad", "name": "House salad", "price": 8},
    {"id": "soda", "name": "Soda", "price": 3},
]


def load_orders() -> list[dict]:
    if not DATA.exists():
        return []
    return json.loads(DATA.read_text(encoding="utf-8"))


def save_orders(orders: list[dict]) -> None:
    DATA.write_text(json.dumps(orders, indent=2), encoding="utf-8")


@mcp.tool()
def list_menu() -> list[dict]:
    """Return the restaurant menu with id, name, and price."""
    return MENU


@mcp.tool()
def place_order(item_id: str, quantity: int, customer: str) -> dict:
    """Place an order for a menu item.

    item_id: menu id such as margherita, pasta, salad, or soda.
    quantity: how many to order. Must be at least 1.
    customer: name for the order.
    """
    item = next((row for row in MENU if row["id"] == item_id), None)
    if item is None:
        return {"ok": False, "error": f"Unknown item_id: {item_id}"}
    if quantity < 1:
        return {"ok": False, "error": "quantity must be at least 1"}

    orders = load_orders()
    order = {
        "id": len(orders) + 1,
        "item_id": item["id"],
        "item_name": item["name"],
        "quantity": quantity,
        "customer": customer,
        "total": item["price"] * quantity,
        "status": "placed",
    }
    orders.append(order)
    save_orders(orders)
    return {"ok": True, "order": order}


@mcp.tool()
def list_orders() -> list[dict]:
    """Return every order that has been placed."""
    return load_orders()


if __name__ == "__main__":
    mcp.run(transport="stdio")