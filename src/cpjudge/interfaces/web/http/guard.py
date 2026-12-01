import hmac


class Guard:
    """Blocks requests that don't come from our own page: wrong Host (DNS rebinding),
    foreign Origin, or a missing/wrong API token."""

    def __init__(self, port, token):
        self.hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        self.origins = {f"http://{h}" for h in self.hosts}
        self.token = token

    def host_ok(self, headers):
        return headers.get("Host", "") in self.hosts

    def api_ok(self, headers):
        origin = headers.get("Origin")
        if origin is not None and origin not in self.origins:
            return False
        return hmac.compare_digest(headers.get("X-Judge-Token", ""), self.token)
