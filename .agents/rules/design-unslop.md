# REGRAS DE DESIGN UI — PADRÃO UNSLOP (PROSPECT-ON)

Inspirado em `heydamir/unslop`: eliminar o visual genérico de IA ("card-ception", poluição de bordas, cores competindo e copy repetitiva) e aplicar design editorial limpo de produto B2B (padrão Linear / Stripe / Vercel) preservando 100% o branding Prospect-On (`#0B101B` obsidiana + `#E04400` laranja + `#F59E0B` âmbar).

1. **ZERO "CARD-CEPTION" (CAIXAS DENTRO DE CAIXAS):**
   - Nunca empilhar caixas com borda dentro de caixas com borda.
   - Preferir **espaço negativo, divisores sutis (`border-y` / `divide-y`) e tabelas/listas expansíveis** em vez de grids de 6–12 cards repetitivos.
   - Selos de credibilidade e faixas informativas devem ser barras horizontais limpas (sem caixas individuais).

2. **UMA ÚNICA COR DE DESTAQUE INTENCIONAL (`#E04400`):**
   - Usar rampa neutra limpa (`bg-canvas`, `bg-elevated`, `border-hairline`) para 90% da tela.
   - Reservar o laranja `#E04400` exclusivamente para **1 ação primária por dobra**. Botões secundários ficam neutros (`bg-surface border-hairline`), evitando competição visual entre laranja, vermelho, verde e amarelo simultâneos.

3. **TIPOGRAFIA EXECUTIVA LEGÍVEL (PÚBLICO 30+/40+/50+ E MONITORES ULTRAWIDE):**
   - Texto de corpo e descrições em `15px`–`16px` (`text-[15px]` / `text-base`), títulos de seção em `22px`–`28px` e Hero em `30px`–`36px`.
   - Evitar textos longos em `text-xs` (`12px`) para explicações ou copy comercial — reservar `12px` apenas para metadados, datas e tags curtas.

4. **COPY DIRETA E SEM REPETIÇÃO:**
   - Nunca repetir a mesma informação no Hero, no subtítulo, no card e na dica.
   - Títulos curtos, números grandes (`tabular-nums`), entregáveis objetivos e zero emojis em interfaces executivas.

5. **HIERARQUIA DE CONTEÚDO (ATÉ 3 BLOCOS PRINCIPAIS POR TELA):**
   - Toda página operacional deve se organizar em no máximo 3 seções claras (ex.: Hero/Cabeçalho -> Ação Principal -> Painel Unificado de Dados), com detalhes secundários em acordeões/expansores sob demanda.
