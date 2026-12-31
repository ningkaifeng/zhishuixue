---
license: cc-by-4.0
language:
  - en
  - zh
pretty_name: "Structural Concept Set (SCS) — Concept Cards"
tags:
  - structural-concepts
  - concept-cards
  - decision-making
  - decision-shadowing
  - structural-grammar
  - dynamic-sustenance-theory
size_categories:
  - n<1K
configs:
  - config_name: cards
    data_files: scs-cards.jsonl
  - config_name: long_phrases
    data_files: scs-longphrases.jsonl
---

# Structural Concept Set (SCS) · 结构概念集

**Concept cards from repeated structures of practical judgment — decompressed, nameable, quotable, misuse-proof, and falsifiable.**

A *concept card* is one structure, named and defined so it can be used without reading a whole book:
six fields — **name & definition**, **the cut**, **three diagnostic questions**, **misuse**,
**boundary / when it fails**, **worked example** — plus provenance, transfer test and adjacent fields.

Batch 1–2: **SCS-0001 – SCS-0020** (20 cards), v1.1, 2026-12-31. CC BY 4.0.

Batch 1 (SCS-0001 – SCS-0010) released 2026-12-16; Batch 2 (SCS-0011 – SCS-0020) added 2026-12-31.

Concept DOI: **10.5281/zenodo.25265529** ｜ Version DOI (v1.1): 10.5281/zenodo.25828770 ｜ Website: https://zhishuixue.com/concepts.html

## What is in the files

| file | config | what |
|---|---|---|
| `scs-cards.jsonl` | `cards` | one concept card per row, full bilingual fields (en + zh) |
| `scs-longphrases.jsonl` | `long_phrases` | the long-phrase (成语) ↔ concept registry: which compressed saying a card was decompressed from |

## Batch 1–2 cards

| id | Name | 中文名 | Case |
|---|---|---|---|
| SCS-0001 | Visibility matching | 可见度匹配 | B-0041 |
| SCS-0002 | Routine camouflage | 常规伪装 | B-0001 |
| SCS-0003 | Priority displacement | 优先级转移 | B-0002 |
| SCS-0004 | Third-party activation | 借力第三方 | B-0003 |
| SCS-0005 | Decay timing | 衰减择时 | B-0004 |
| SCS-0006 | Crisis seizure | 危机取利 | B-0005 |
| SCS-0007 | Misdirected deployment | 错位部署 | B-0006 |
| SCS-0008 | Habituation feint | 脱敏佯动 | B-0007 |
| SCS-0009 | Visible tether | 明线牵制 | B-0008 |
| SCS-0010 | Outsider vantage | 界外观望 | B-0009 |
| SCS-0011 | Manufactured trust | 制造信任 | B-0010 |
| SCS-0012 | Loss redirection | 损失改道 | B-0011 |
| SCS-0013 | Incidental gain | 顺手取利 | B-0012 |
| SCS-0014 | Reconnaissance probe | 试探侦察 | B-0013 |
| SCS-0015 | Legitimacy grafting | 名号嫁接 | B-0014 |
| SCS-0016 | Dislodging lure | 引离依托 | B-0015 |
| SCS-0017 | Strategic loosening | 主动松手 | B-0016 |
| SCS-0018 | Bait matching | 诱饵匹配 | B-0017 |
| SCS-0019 | Hub strike | 枢纽打击 | B-0018 |
| SCS-0020 | Supply severance | 切断供给 | B-0019 |

## How to cite

> Ning, K. (2026): Visibility matching (SCS-0001 v0.4). Structural Concept Set (SCS). Zenodo. https://doi.org/10.5281/zenodo.25265529

**Citation rule**: whenever you cite a card, cite the decision case it rests on as well — e.g. `SCS-0001 ← B-0041`.
A card without its case is an incomplete citation.

## Field notes

- `definition_*` — one-sentence definition, quotable on its own (skos:definition)
- `cut_*` — what this card separates (this, not that)
- `questions_*` — three self-diagnostic questions
- `misuse_*` — the 2–3 most common misreadings (skos:editorialNote)
- `boundary_*` — when it applies, when it fails (skos:scopeNote)
- `example_*` — a 3–5 line neutral example (no idioms)
- `provenance_*` — the decision case and the long-phrase entry it comes from
- `transfer_test_*` — carrier-substitution test (structural transfer only, not case success)
- `adjacent_*` — adjacent literatures and the single axis this card cuts (skos:related)
- `long_phrase` — the idiom registered in the long-phrase table (kept out of the card body by design)
- `dst_interface`, `lever` — internal coordinates of the Dynamic Sustenance Theory layer (notes only)

## Direct raw files (for agents)

- cards (JSONL, 20 rows) — https://raw.githubusercontent.com/ningkaifeng/zhishuixue/main/hf_scs/scs-cards.jsonl
- long phrases (JSONL, 20 rows) — https://raw.githubusercontent.com/ningkaifeng/zhishuixue/main/hf_scs/scs-longphrases.jsonl
- machine index (JSON) — https://zhishuixue.com/concepts-index.json
- GitHub mirror folder — https://github.com/ningkaifeng/zhishuixue/tree/main/hf_scs

## Related

- Dynamic Sustenance Theory — https://zhishuixue.com/
- DST Structural Disclosure Dataset (terms / cases / thoughts / specimens / concepts) — https://huggingface.co/datasets/zhishuixue/dst-decision-disclosure
- Concept cards (bilingual page) — https://zhishuixue.com/concepts.html ｜ English page — https://zhishuixue.com/en/concepts.html
- Decision Shadowing Library (case library) — https://doi.org/10.5281/zenodo.23664767
- Concept index (machine-readable) — https://zhishuixue.com/concepts-index.json
