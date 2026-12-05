import os

keywords = ['EMEB Rodrigo Damiano', 'Lavagem com hidrojato', 'quadra poliesportiva', 'salas de aula e refeitórios', 'impermeabilização e pintura']
matches = []
for root, dirs, files in os.walk('backend'):
    for file in files:
        if file.endswith('.py'):
            p = os.path.join(root, file)
            try:
                with open(p, encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    for kw in keywords:
                        if kw in content:
                            matches.append(f"{p}: contains '{kw}'")
            except Exception:
                pass

for m in sorted(set(matches)):
    print(m)
