with open("backend/src/agents/hermes_bidding_agent.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def _build_deterministic_opportunity")
print(text[idx:idx+1500])
