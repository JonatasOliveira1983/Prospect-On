with open("backend/src/agents/hermes_bidding_agent.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("def analyze_opportunity")
print(text[idx+1000:idx+2500])
