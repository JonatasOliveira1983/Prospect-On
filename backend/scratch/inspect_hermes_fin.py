with open("backend/src/agents/hermes_bidding_agent.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def _build_deterministic_opportunity")
idx2 = text.find("engenharia_financeira_tributos", idx)
print(text[idx2-100:idx2+800])
