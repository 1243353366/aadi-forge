"""7. Breadcrumb provenance booster: scan YOUR OWN text, redact suspected
secrets to type/location/hash (never value), suggest intentional markers."""
import hashlib,re
SECRET=re.compile(r"(?i)[\"']?([A-Za-z0-9_-]*(?:api[_-]?key|access[_-]?token|token|passwd|password|pwd|secret|private[_-]?key)(?:[_-][A-Za-z0-9]+)*)[\"']?\s*[:=]\s*[\"']?(\S+)")
PLACEHOLDER=re.compile(r"(?i)^(\$\{[^}]+\}|<[^>]+>|\*+|null|none|redacted|changeme|example|your[-_](api[-_]?key|token|secret|password))$")
def scan(text):
    findings=[]
    if not isinstance(text,str): raise TypeError("text str")
    for m in SECRET.finditer(text[:200_000]):
        if PLACEHOLDER.match(m.group(2).strip("\"'.,;")): continue
        findings.append({"type":m.group(1).lower(),"location":m.start(),
          "value_length":len(m.group(2)),
          "value_emitted":False,"risk":"dangerous_presence_not_intent"})
    return {"findings":findings[:200],"findings_capped":len(findings)>200,"verdict":None,
      "alternatives":["test fixture","placeholder","accidental disclosure","false flag"]}
def intentional_marker(repo,session_tag,date):
    for v in (repo,session_tag,date):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+",str(v)): raise ValueError("marker fields alphanumeric only")
    return (f"<!-- provenance: repo={repo} session={session_tag} date={date} "
            f"disclosed=true tracking=false -->\n"
            f"Visible canary: this artifact was made in session {session_tag}. "
            "Tag identifies a session, never a person.")
