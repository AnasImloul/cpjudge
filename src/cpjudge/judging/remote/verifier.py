from ...infra.remote.session import signed_in
from ..checkers.fingerprint import fingerprint


class RemoteVerifier:
    """One `judge test` / `judge submit` run of an imported problem, checked by the server group by group."""

    def __init__(self, pdir, meta, kind, lang):
        self.slug, self.version = pdir.name, int(meta["remote_version"])
        self.checker, self.kind, self.lang = meta.get("checker", "exact"), kind, lang
        self.remote = signed_in(meta["remote_server"])
        self.id = None

    def check(self, group, outputs):
        """`outputs`: [(test name, output text)] in the order they ran. Returns the server's answer:
        {ok, complete, solved} or {ok: False, failed, expected, truncated}."""
        if self.id is None:
            self.id = self.remote.post(f"/api/problems/{self.slug}/submissions",
                                       {"version": self.version, "kind": self.kind, "lang": self.lang})["id"]
        payload = []
        for name, text in outputs:
            digest = fingerprint(self.checker, text)
            payload.append({"name": name, "hash": digest} if digest else {"name": name, "output": text})
        return self.remote.post(f"/api/submissions/{self.id}/check", {"group": group, "outputs": payload})
