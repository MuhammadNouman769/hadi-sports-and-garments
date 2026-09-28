from urllib.parse import quote


def build_order_whatsapp_link(whatsapp_number, order):
    """
    Builds a wa.me deep link pre-filled with the full order summary so the
    customer just taps 'send' on WhatsApp to confirm their order with the shop.
    """
    lines = [
        f"Hello Hadi Sports! 👋 I'd like to confirm my order *{order.order_number}*.",
        "",
        f"*Customer:* {order.customer.name}",
        f"*Phone:* {order.customer.phone}",
        f"*Address:* {order.customer.address}, {order.customer.city}",
        "",
        "*Order Items:*",
    ]
    for item in order.items.all():
        lines.append(f"- {item.product_title} x{item.quantity} = Rs. {item.total_price}")

    lines += [
        "",
        f"*Subtotal:* Rs. {order.subtotal}",
        f"*Shipping:* Rs. {order.shipping_fee}",
        f"*Total:* Rs. {order.total_amount}",
        f"*Payment Method:* {order.payment_method}",
    ]
    if order.notes:
        lines.append(f"*Notes:* {order.notes}")

    message = "\n".join(lines)
    return f"https://wa.me/{whatsapp_number}?text={quote(message)}"
