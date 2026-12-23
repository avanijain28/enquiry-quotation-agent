import csv
import json
import os

from groq import Groq

MODEL = os.getenv("MODEL", "openai/gpt-oss-120b")


def load_inventory(path="inventory.csv"):
    with open(path, newline="") as f:
        return {row["product"].lower(): row for row in csv.DictReader(f)}


def extract_order(message, products):
    """LLM customer ke message se product aur quantity nikalta hai."""
    client = Groq()  # GROQ_API_KEY environment se leta hai
    prompt = (
        "Extract the order from the customer message. "
        f"Allowed products: {', '.join(products)}. "
        'Reply only in JSON: {"items": [{"product": "name", "quantity": 1}]}. '
        "Use an allowed name when it matches, else keep the customer's word. "
        "If quantity is missing, use 0."
    )
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": message},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )
    return json.loads(reply.choices[0].message.content)["items"]


def make_quotation(items, inventory):
    """Stock check aur total Python karta hai, LLM nahi."""
    lines, total = ["QUOTATION (draft)"], 0
    for item in items:
        name = str(item["product"]).lower()
        qty = int(item["quantity"])
        row = inventory.get(name)
        if row is None:
            lines.append(f"- {name}: not in our catalogue")
        elif qty <= 0:
            lines.append(f"- {name}: please confirm quantity")
        elif qty > int(row["stock"]):
            lines.append(f"- {name}: only {row['stock']} in stock (asked {qty})")
        else:
            amount = qty * float(row["price"])
            total += amount
            lines.append(f"- {name}: {qty} x Rs {row['price']} = Rs {amount:.2f}")
    lines.append(f"Total: Rs {total:.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    inventory = load_inventory()
    message = input("Customer enquiry: ")
    items = extract_order(message, inventory)
    print(make_quotation(items, inventory))
