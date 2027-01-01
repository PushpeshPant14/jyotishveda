---
name: grounded-jyotish-insights
description: >-
  Enforces JyotishVeda's dual-mode (non-astrologer + scholar) interpretation
  standards, gemstone safety rules, and anti-hallucination AI checks. Use when
  editing insights.py, playbook.py, interpretations.py, synastry_qa.py,
  PlaybookTab.tsx, or ReadingsAiTab.tsx.
---

# Grounded Jyotish Insights & Safety

Every reading, remedy, Q&A answer, and AI response must be verifiable against the computed DE441 JSON chart payload.

## Non-Negotiable Grounding Rules

1. **Dynamic, never generic:** Every takeaway, Do/Don't, Wealth channel, Prosperity window, or Career strategy must cite the exact computed placements (sign, house, degree, Shadbala ratio, SAV bindus, D2/D9/D10 lord, or active MD/AD/PD).
2. **Reading Depth Triad (`plain | balanced | scholar`):**
   - `plain`: Clear, everyday language free of unexplained Sanskrit jargon.
   - `balanced`: Plain English takeaway paired with a compact monospace `basis` / technical line.
   - `scholar`: Full classical notation (dignity, Avastha, Bhava Chalit, BPHS lordships, Shadbala ratios).
3. **Gemstone & Remedy Safety Screen:**
   - Only mark gemstones `recommended` for functional benefics (Lagna/5th/9th lords or Yogakaraka not debilitated/combust in Dusthana).
   - Mark **Rahu/Ketu** and pure **Dusthana (6/8/12)** lords as `avoid` (recommend Mantra, Dana, and Lifestyle habits instead).
   - Mark **Maraka (2/7)** lords without Trikona rulership as `caution`.
   - Zero fear-mongering, fatalism, or medical/legal/financial claims.
4. **BYOK AI Anti-Hallucination Check:**
   - Build prompts strictly via `build_grounded_ai_prompt(chart, question)`.
   - Never persist user API keys on the backend (browser `localStorage` only).
   - Always pass LLM output through `verify_ai_response_placements(text, chart)` and surface any flagged `<Planet> in <WrongSign>` mismatch badge in the UI.
5. **Explain Simply Popovers:** Wrap specialized Sanskrit terms in `<ExplainTerm term="..." context="..." />` (adding new terms to `GLOSSARY` in `ExplainTerm.tsx` and `GLOSSARY_QUICK` in `CommandPalette.tsx`).
