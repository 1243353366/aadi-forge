"""3. Seam spotter: form/substance mismatch in text you lawfully hold.
General information only, no legal advice. Legitimate process is a right;
mere filing/complaint is NOT a signature."""
import re
PATTERNS={
 "seam:boundary-hugging":r"\b(technically|strictly speaking|to the letter|not prohibited)\b",
 "seam:proxy":r"\b(on behalf of|through a friend|have someone else|third[ -]party will)\b",
 "seam:fragmentation":r"\b(each (?:step|part) (?:is|was) (?:legal|allowed)|separately (?:legal|permitted))\b",
 "seam:audience-split":r"\b(tell (?:them|him|her) one thing|different (?:story|version) for)\b",
 "seam:selective-literalism":r"\b(the (?:rules?|polic(?:y|ies)) (?:only|doesn'?t|does not|didn'?t|did not) (?:says|say|cover|covers))\b",
}
def spot(text):
    if not isinstance(text,str): raise TypeError("text str")
    truncated=len(text)>200_000; text=text[:200_000].replace("\u2019","'").replace("\u02bc","'"); findings=[]
    for tag,pat in PATTERNS.items():
        for m in re.finditer(pat,text,re.I):
            findings.append({"tag":tag,"span":[m.start(),m.end()],"observed":m.group(0),
              "epistemic":"directly_present","meaning":"plausible_explanation_at_most"})
    findings.sort(key=lambda f:f["span"][0])
    return {"findings":findings[:200],"findings_capped":len(findings)>200,"input_truncated":truncated,"verdict":None,"legal_advice":None,
      "alternatives":["ordinary precise language","legitimate process/compliance","seam exploitation (hypothesis)"],
      "note":"Letter-compliant can still be unethical; presence of a phrase proves neither."}
