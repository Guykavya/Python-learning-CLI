class OutboundGuard:
    def __init__(self, allowed_domains, max_per_conversation):
        self.allowed_domains = tuple(d.lower() for d in allowed_domains)
        self.max_per_conversation = max_per_conversation
        self._sent = {}

    def _domain(self, to):
        if not isinstance(to, str) or to.count("@") != 1:
            return None
        local, domain = to.split("@")
        domain = domain.strip().lower()
        if domain.endswith("."):
            domain = domain[:-1]
        if not local.strip() or not domain:
            return None
        return domain

    def allow(self, conversation, to):
        domain = self._domain(to)
        if domain is None:
            return False, "refused: invalid recipient address"
        if not any(domain == d or domain.endswith("." + d) for d in self.allowed_domains):
            return False, f"refused: domain {domain} is not allowed"
        if self.sent(conversation) >= self.max_per_conversation:
            return False, f"refused: send limit of {self.max_per_conversation} reached for this conversation"
        self._sent[conversation] = self.sent(conversation) + 1
        return True, ""

    def sent(self, conversation):
        return self._sent.get(conversation, 0)
