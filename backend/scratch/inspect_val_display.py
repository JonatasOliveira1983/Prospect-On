with open("backend/src/agents/hermes_bidding_agent.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def _build_deterministic_opportunity")
idx2 = text.find("val_display", idx)
print(text[idx2-200:idx2+400])
