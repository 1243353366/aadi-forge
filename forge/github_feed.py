"""Feed aadi-forge public GitHub metadata: owned repos (incl. forks)
+ starred repos, public API only, no token, private excluded.
Metadata snapshot only - no code contents, no person verdict.
Evidence graph: observed nodes, plausible edges with competing
explanations ordinary-first, verdict always None."""
import json, urllib.request, datetime
from .evidence_graph import Graph

API = "https://api.github.com"
FIELDS = ("full_name","name","owner","html_url","description","fork",
  "stargazers_count","forks_count","language","topics","created_at",
  "updated_at","pushed_at","size","default_branch","license","archived",
  "disabled","visibility","private")

def _get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "aadi-forge-public-snapshot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def _paged(url):
    out, page = [], 1
    while page <= 20:  # hard cap
        data = _get(f"{url}{'&' if '?' in url else '?'}per_page=100&page={page}")
        if not isinstance(data, list):
            raise ValueError("unexpected API shape")
        out += data
        if len(data) < 100:
            break
        page += 1
    return out

def _clean(repo):
    if repo.get("private") or repo.get("visibility") not in (None, "public"):
        return None
    d = {k: repo.get(k) for k in FIELDS}
    d["owner"] = (repo.get("owner") or {}).get("login")
    d["license"] = (repo.get("license") or {}).get("spdx_id")
    d["topics"] = repo.get("topics") or []
    return d

def fetch_snapshot(username):
    owned = [c for c in (_clean(r) for r in
             _paged(f"{API}/users/{username}/repos?type=owner")) if c]
    starred = [c for c in (_clean(r) for r in
               _paged(f"{API}/users/{username}/starred")) if c]
    owned_names = {r["full_name"] for r in owned}
    for r in owned:
        r["relation"] = "fork" if r["fork"] else "owned"
        r["starred_by_owner"] = r["full_name"] in {s["full_name"] for s in starred}
    for r in starred:
        r["relation"] = "starred-owned" if r["full_name"] in owned_names else "starred"
    return {"username": username,
            "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "source": "GitHub public API, unauthenticated, metadata only",
            "private_excluded": True,
            "owned_count": len(owned),
            "fork_count": sum(1 for r in owned if r["fork"]),
            "starred_count": len(starred),
            "owned": sorted(owned, key=lambda r: r["full_name"].lower()),
            "starred": sorted(starred, key=lambda r: r["full_name"].lower()),
            "verdict": None,
            "unknown": ["motive", "authorship of individual commits",
                        "private repositories (excluded by design)"]}

def build_graph(snapshot):
    g = Graph()
    user = snapshot["username"]
    g.add_node(f"user:{user}", user, "github", ["evidence:public-metadata"],
               "api.github.com/users/" + user)
    seen = set()
    for rel, repos in (("owned", snapshot["owned"]),
                       ("starred", snapshot["starred"])):
        for r in repos:
            nid = "repo:" + r["full_name"]
            if nid not in seen:
                tags = ["repo:" + r["name"].lower(),
                        "evidence:public-metadata"]
                if r["fork"]:
                    tags.append("evidence:fork")
                if r.get("language"):
                    tags.append("evidence:lang-" + r["language"].lower().replace(" ", "-"))
                g.add_node(nid, r["full_name"], r["full_name"], tags,
                           r["html_url"] or "")
                seen.add(nid)
            g.add_edge(f"user:{user}", nid, rel,
                       ["ordinary public portfolio/bookmark activity",
                        "shared author/agent templates across repos",
                        "coordinated framing (unproven)"])
    return g.export()
