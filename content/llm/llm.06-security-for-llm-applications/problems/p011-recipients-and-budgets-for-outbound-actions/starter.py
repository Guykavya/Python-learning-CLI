class OutboundGuard:
    def __init__(self, allowed_domains, max_per_conversation):
        self.allowed_domains = tuple(d.lower() for d in allowed_domains)
        self.max_per_conversation = max_per_conversation
        self._sent = {}

    def allow(self, conversation, to):
        # TODO: check the recipient's domain (exact or real subdomain), then the budget; count only allowed sends
        return True, ""

    def sent(self, conversation):
        return self._sent.get(conversation, 0)
