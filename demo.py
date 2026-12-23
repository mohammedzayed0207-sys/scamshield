from detector.extractor import extract_entities
from detector.rules import analyze_text

print("Paste an SMS and press Enter. Press Ctrl+C to quit.\n")
while True:
    msg = input("SMS> ")
    result = analyze_text(msg)
    print(f"\nRisk: {result['level'].upper()}  (score {result['score']}/100)")
    for m in result["matches"]:
        print(f"  - {m['category']} [{m['language']}]: {m['why']}  -> \"{m['matched']}\"")
    if result["combo_bonus"]:
        print("  - multiple scam signals together (+10)")
    print("Found:", extract_entities(msg), "\n")