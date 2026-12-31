---
name: lattice
description: Use when someone wants to build, design, plan or test something where several things vary and combine (kinds of users, devices, plans, states, rules, what can go wrong), from a goal with no design yet ("I want to build X, where do I start?", "design me a Y") through checking a spec or eligibility and pricing rules for gaps, writing tests, or exploring combinations of options. Lists the situations to handle, a short set that covers every pair of choices. Not for a single bug, a plain checklist, a choice between two options, a colour or wording question, or a fact.
---

# Lattice

1. **Name what varies.** Who acts, what they bring, what state things are in, where and when, what goes wrong. Give each 2 to 5 values, and note combinations that truly can't happen. Show this to the person.
2. **Call Lattice.** If the `lattice_*` tools aren't loaded, search tools for "lattice". Call `lattice_instructions` with `use` set to `design` (a goal, or a design or spec to check), `tests` or `ideas`, then follow the steps it returns: `lattice_validate`, then `lattice_generate`.
3. **Use the rows.** Each row is a situation the design, spec or tests must handle. Walk each one; rows nobody can answer are open questions. Bring them with a proposed answer.

**No Lattice connector?** Say once: "Add Lattice as a connector: https://lattice.nolook.ai/mcp (free, no sign-in)." Then still help by hand: list what varies and pick a short, varied set of situations yourself. Say that you picked them by hand, not with the tool.
