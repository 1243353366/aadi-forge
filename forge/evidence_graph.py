"""1. Cross-repo evidence graph. Tags: idl:*, seam:*, mcp:*.
Observed/inferred/unknown kept separate; competing explanations mandatory."""
import copy, hashlib, json
ALLOWED_PREFIXES=("idl:","seam:","mcp:","repo:","evidence:")
class Graph:
    def __init__(self): self.nodes={}; self.edges=[]
    def add_node(self,node_id,label,repo,tags=(),provenance=""):
        if not node_id or node_id in self.nodes: raise ValueError("unique node_id required")
        bad=[t for t in tags if not t.startswith(ALLOWED_PREFIXES)]
        if bad: raise ValueError(f"bad tags {bad}")
        h=hashlib.sha256(json.dumps([node_id,label,repo,sorted(tags),provenance],sort_keys=True).encode()).hexdigest()
        self.nodes[node_id]={"id":node_id,"label":label,"repo":repo,"tags":sorted(tags),
            "provenance":provenance,"sha256":h,"epistemic":"directly_present"}
        return copy.deepcopy(self.nodes[node_id])
    def add_edge(self,src,dst,relation,alternatives):
        if src not in self.nodes or dst not in self.nodes: raise KeyError("unknown node")
        if isinstance(alternatives,str) or len(alternatives)<2: raise ValueError("competing explanations required (>=2, ordinary first)")
        e={"src":src,"dst":dst,"relation":relation,"alternatives":list(alternatives),
           "epistemic":"plausible_explanation","verdict":None}
        self.edges.append(e); return copy.deepcopy(e)
    def by_tag(self,tag): return copy.deepcopy([n for n in self.nodes.values() if tag in n["tags"]])
    def export(self):
        return {"nodes":copy.deepcopy(list(self.nodes.values())),"edges":copy.deepcopy(self.edges),"verdict":None,
                "unknown":["motive","authorship","intent"]}
def demo():
    g=Graph()
    g.add_node("causation:grievance","Grievance doc","causation",["repo:causation","idl:leverage","seam:letter-vs-ethics"],"docs/GRIEVANCE_STALKING.md")
    g.add_node("lab:stylometry","Pronoun layer","cognitive-stylometry-lab",["repo:lab","evidence:observed-counts"],"docs/stylometry-action-pronouns.md")
    g.add_edge("causation:grievance","lab:stylometry","cross-reference",
        ["ordinary documentation linking","shared author templates","coordinated framing (unproven)"])
    return g.export()
