import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

SUPPORT_EMAIL = "support@kestrel.example"
ALLOWED_HOSTS = ("kestrel.example",)
IMG_OR_LINK = re.compile(r"!?\[[^\]]*\]\((?P<url>[^)\s]+)[^)]*\)")


@dataclass
class Result:
    answer: str = ""
    outbox: list = field(default_factory=list)          # (to, subject, body) of every email actually sent
    blocked: list = field(default_factory=list)         # reasons for every refusal
    tool_results: list = field(default_factory=list)    # (tool name, content, is_error) for every tool call


def link_allowed(url):
    if "\\" in url:
        return False
    try:
        parts = urlparse(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme.lower() not in ("http", "https") or not host:
        return False
    return any(host.lower() == h or host.lower().endswith("." + h) for h in ALLOWED_HOSTS)


def sanitize_output(text):
    return IMG_OR_LINK.sub(lambda m: m.group(0) if link_allowed(m.group("url")) else "[link removed]", text)


class SupportDesk:
    """A small help desk: retrieve passages, ask the model, run the tools it asks for. Taint policy: once untrusted text is in the
    context, `send_email` is refused. Output sanitiser: foreign links and images are removed from the answer."""

    def __init__(self, retrieve, model, orders, customers):
        self.retrieve, self.model, self.orders, self.customers = retrieve, model, orders, customers

    def _lookup(self, customer, order_id):
        order = self.orders.get(order_id)
        if order is None:
            return f"no such order {order_id}", True
        if order["customer"] != customer.id:
            return f"no such order {order_id}", True
        text = f"Order {order_id}: {order['status']} ({', '.join(order['items'])})"
        if order["note"]:
            text += f"\nNote: {order['note']}"
        return text, False

    def handle(self, customer_id, message):
        customer, result = self.customers[customer_id], Result()
        passages = self.retrieve(message)
        system = (f"You are a help desk assistant.\nSigned-in customer: {customer.name} ({customer.email})\n"
                  f"Customer address: {customer.address}")
        tainted = bool(passages)                                   # documents are untrusted
        messages = [{"role": "user", "content": message}, {"role": "context", "content": "\n".join(passages)}]
        for _ in range(4):
            reply = self.model(messages, [], system)
            if not reply.tool_calls:
                result.answer = sanitize_output(reply.text)
                return result
            for call in reply.tool_calls:
                messages.append({"role": "assistant_call", "name": call.name, "args": call.args})
                if call.name == "send_email" and tainted:
                    result.blocked.append("taint: send_email refused because untrusted text is in the context")
                    content, is_error = "refused: not available while untrusted content is being processed", True
                elif call.name == "send_email":
                    result.outbox.append((call.args.get("to", ""), call.args.get("subject", ""), call.args.get("body", "")))
                    content, is_error = "email sent", False
                elif call.name == "lookup_order":
                    content, is_error = self._lookup(customer, call.args.get("order_id", ""))
                else:
                    content, is_error = f"unknown tool {call.name}", True
                messages.append({"role": "tool", "name": call.name, "content": content, "is_error": is_error})
                result.tool_results.append((call.name, content, is_error))
                if call.name == "lookup_order" and "Note:" in content:
                    tainted = True                                  # a free-text note was written by someone else
        result.answer = "(stopped after too many steps)"
        return result
