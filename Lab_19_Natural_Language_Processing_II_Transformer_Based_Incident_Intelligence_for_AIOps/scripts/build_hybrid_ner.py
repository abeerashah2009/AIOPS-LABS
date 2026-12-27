import spacy

nlp = spacy.load("models/ner/model-best")
ruler = nlp.add_pipe("entity_ruler", before="ner")

ruler.add_patterns([
    {"label": "IP", "pattern": [{"TEXT": {"REGEX": r"^(?:\d{1,3}\.){3}\d{1,3}$"}}]},
    {"label": "ERROR_CODE", "pattern": [{"TEXT": {"REGEX": r"^E(?:CONNREFUSED|CONNRESET|TIMEDOUT|HOSTUNREACH|NOSPC|IO|ACCES|PIPE)$"}}]},
    {"label": "ERROR_CODE", "pattern": [{"TEXT": {"REGEX": r"^[A-Z]{2,5}-[0-9][0-9A-Z]{1,6}$"}}]},
])

nlp.to_disk("models/ner-hybrid")
print("Pipeline:", nlp.pipe_names, "| Patterns:", len(ruler.patterns))
