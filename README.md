# OperatorAI

**An AI team that runs your small business on WhatsApp.**

Customer messages an order. Behind the scenes, a team of specialised agents
handles it end to end — sales, inventory, payments, and a nightly report for
the owner. A human steps in only when the AI is stuck.

```
Customer (WhatsApp) ──► Sales Agent ──► Inventory Agent ──► Payments Agent
                              │                                    │
                              └──── human handoff if stuck ◄───────┘
Owner ◄── nightly report ── Manager Agent
```

## Design rules

1. **Numbers come from the database, never from the language model.**
   Prices, totals and stock are deterministic and unit-tested. The LLM only
   understands and phrases — it can never invent a price.
2. **Zero-dependency core.** The simulator runs on plain Python 3.10+,
   no installs, so anyone can try it in one click.
3. **Pluggable LLM.** Bring your own key (OpenAI / Gemini / local model);
   the agents work through one small interface.

## Try it (30 seconds)

```bash
git clone https://github.com/shahmproo/operator-ai
cd operator-ai
python -m app.server        # open http://localhost:8000
```

Then type: `2 chicken burgers and a cold drink` — or `menu`.

## Status

- [x] **Week 1 — Foundation:** menu/stock/orders database, Sales Agent
      (order parsing, totals, stock checks, human handoff), WhatsApp-style
      simulator, unit tests
- [x] **Week 2 — Full agent team:** Inventory + Payments + Manager agents, owner dashboard, WhatsApp webhook adapter
- [ ] Week 3 — Live WhatsApp number + real payment gateway (JazzCash/Stripe)
- [ ] Week 4 — Pilot with a real restaurant

## Tests

```bash
python tests/test_sales.py
```

Built by [Syed Muhammad Shahmeer Ahmed](https://github.com/shahmproo) —
AI automation engineer, Karachi → remote.
