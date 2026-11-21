from cinebot.nlp import load_classifier

traps = [
    "Me encantó.",
    "Me encantó. Un diez.",
    "Me dormí a los diez minutos. Imprescindible.",
    "No es que no me gustara.",
    "😍😍😍",
    "🤮🤮🤮",
]
for text, result in zip(traps, load_classifier()(traps)):
    print(f"{result['label']:<9} {result['score']:.2f}  {text}")
