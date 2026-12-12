"""9. Fiction/myth emotion naming. Character mirror != confession.
No score, no diagnosis. Crisis gets human support, not classification."""
CRISIS="If you might act on urges to harm yourself or others: call/text 988 (US) or 911."
PROMPTS=["Which character/god/song is carrying this feeling today?",
 "What would they do? What will you do instead, in one plain sentence?",
 "Name the emotion plainly, even badly: angry / afraid / ashamed / grieving / bored?",
 "What job can angry-you do for the next hour that protects future-you?"]
def session(mirror,plain_sentence):
    if not mirror or not plain_sentence: raise ValueError("mirror and plain sentence required")
    return {"mirror":mirror,"plain_sentence":plain_sentence,"prompts":PROMPTS,
      "mirror_is_confession":False,"score":None,"diagnosis":None,"crisis":CRISIS,"verdict":None}
