"""6. Stylometry extremes simulator. Synthetic labelled. Observed counts
only; NO distancing/credibility/diagnosis score anywhere."""
import re
FIRST={"i","me","my","mine","myself","we","us","our","ours","ourselves","i'm","i've","i'll","i'd","we're","we've","we'll","we'd"}
THIRD={"he","she","they","him","her","them","his","hers","their","theirs","himself","herself","themselves","he's","she's","they're","they'll","they've","he'll","she'll","he'd","she'd"}
ACTION={"hit","took","take","ran","run","built","build","broke","break","helped","help","watched","watch","followed","follow","sent","send","kept","keep","grabbed","grab","struck","strike","entered","enter","leave","said","say","told","tell","caused","cause","forced","force","approached","approach"}  # list-matched only; unlisted verbs missed (FP/FN eval)
def counts(text):
    if not isinstance(text,str): raise TypeError("text str")
    toks=re.findall(r"[a-z']+",text.lower().replace("\u2019","'"))
    f=sum(t in FIRST for t in toks); th=sum(t in THIRD for t in toks)
    return {"tokens":len(toks),"first_person":f,"third_person":th,
      "action_verbs":sum(t in ACTION for t in toks),
      "third_share_of_pronouns":th/(f+th) if f+th else None}
EXTREMES={
 "A_novelist":"She ran. He followed her. They watched them. She took it. He kept his.",
 "B_witness":"She ran. He followed her. They watched them. She took it. He kept his.",
 "C_regulating":"She ran. He followed her. They watched them. She took it. He kept his.",
 "D_lab_deception":"She ran. He followed her. They watched them. She took it. He kept his.",
}
def extremes():
    return {"synthetic":True,"cases":{k:counts(v) for k,v in EXTREMES.items()},
      "lesson":"Identical distribution, four causes. Counts cannot select among them.",
      "alternatives":["genre/audience","fictional framing","emotion regulation","focus on others","distancing (last, unproven)"],
      "unknown":["deception","trauma","diagnosis","sincerity","credibility"],"verdict":None}
