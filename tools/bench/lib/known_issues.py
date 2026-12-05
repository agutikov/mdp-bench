"""The known issues of tools/bench/issues.toml: what a sweep's skip, the manifest and the annotations name an issue by."""
import os
import re
import tomllib

PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "issues.toml"))
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)+$")


def load(path=PATH):
    """{id: {"status": open|closed, "title": text}}; ValueError on a malformed file."""
    with open(path, "rb") as f:
        raw = tomllib.load(f)
    out = {}
    for i in raw.get("issue", []):
        ident = i.get("id", "")
        if not NAME.match(ident) or ident in out or i.get("status") not in ("open", "closed") or not i.get("title"):
            raise ValueError("%s: issue %r: an id of words joined by `-` used once, status open or closed, a title" % (path, ident))
        out[ident] = {"status": i["status"], "title": i["title"]}
    return out


def open_state(path=PATH):
    """{id: True while the issue is open}."""
    return {k: v["status"] == "open" for k, v in load(path).items()}
