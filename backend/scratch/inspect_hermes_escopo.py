with open("backend/src/agents/hermes_bidding_agent.py", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("escopo_detalhado_projeto")
print(text[idx-50:idx+600])
