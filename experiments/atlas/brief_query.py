import re,sys
# Mechanical memory query from a brief: distinct words of 4+ letters, in order of first appearance, up to 300 chars.
t=open(sys.argv[1]).read().lower(); seen=[]; out=""
for w in re.findall(r"[a-z][a-z\-]{3,}", t):
    if w in seen: continue
    if len(out)+len(w)+1>300: break
    seen.append(w); out=(out+" "+w).strip()
print(out)
