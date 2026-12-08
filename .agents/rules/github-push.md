# REGRA DE PUSH PARA O GITHUB (PROSPECT-ON)

1. **Onde está o token:**
   - O token de acesso pessoal do GitHub está armazenado localmente na variável `GITHUB_TOKEN` dentro de `backend/.env` (arquivo ignorado pelo `.gitignore`).
   - **Nunca** grave o valor do token em arquivos `.md`, código-fonte ou `.git/config`.

2. **Como executar `git push` sem travar no Windows Credential Manager:**
   - No Windows PowerShell, `git push` padrão pode travar aguardando o Git Credential Manager (`manager`).
   - Sempre leia `GITHUB_TOKEN` de `backend/.env` e execute o push desativando o prompt e o credential helper naquela chamada:

```powershell
$env:GIT_TERMINAL_PROMPT = "0"
$token = (Select-String -Path "backend\.env" -Pattern "^GITHUB_TOKEN=(.+)$").Matches[0].Groups[1].Value.Trim()
git -c credential.helper="" push "https://x-access-token:$token@github.com/JonatasOliveira1983/Prospect-On.git" main
```

3. **Pós-push:**
   - Execute `git -c credential.helper="" fetch origin` para manter `origin/main` sincronizado localmente.
