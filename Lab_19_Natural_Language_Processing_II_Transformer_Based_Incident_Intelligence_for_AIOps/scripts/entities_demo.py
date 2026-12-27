import spacy

PROBES = [
    "Firewall dropped traffic from 192.168.200.17 to cache-west-a, code ECONNREFUSED",
    "payments-api on web-12.prod.local returned HTTP-503 to 10.20.30.40",
    "Lots of errors today, nobody knows why",
]

def extract_entities(doc):
    out = {}
    for ent in doc.ents:
        out.setdefault(ent.label_, set()).add(ent.text)
    return {k: sorted(v) for k, v in sorted(out.items())}

for path in ("models/ner/model-best", "models/ner-hybrid"):
    nlp = spacy.load(path)
    print(f"\n== {path} ==")
    for text in PROBES:
        print(extract_entities(nlp(text)))
