# Signal Desk (weekly_tech_news)

A personal, twice-weekly technology briefing written by Claude acting as a technology expert, not a reporter.
It publishes on **Sunday** (Tech and AI) and **Thursday** (CS and algorithms research plus concept primers), Riyadh time.

Every entry is numbered, tagged by field, summarized, followed by Claude's own take, and backed by references.
The live page is a private Claude artifact. This repository is the durable archive and the source of the project.

> **Read this first.** Everything here is written by an AI from web search results. Entries carry a confidence label
> (Confirmed, Reported, Unverified, Background). Most are *Reported*: no primary source was opened. Opinions are
> Claude's, not the repository owner's. Check anything that matters before you act on it.

## IDs

`PREFIX-00000`: a field prefix and a five-digit counter that never resets and is never reused.

| Prefix | Field |
|---|---|
| AI | AI news |
| LAI | Local AI, open-weight models, notable repos |
| TEC | General technology and science |
| KSA | Saudi Arabia technology (written in Arabic) |
| DEV | Flutter, Dart, iOS, Swift, React, web and mobile |
| ARC | Software architecture |
| OPS | DevOps, cloud, security operations |
| ROB | Robotics, sensors, IoT, edge hardware |
| CS | Computer science and algorithms research |
| LRN | Concept primers (things worth knowing that are not news) |

To dig deeper into something, give any agent the ID, for example `AI-00004`. The full record is at
`data/items/AI-00004.json`; [INDEX.md](INDEX.md) lists every ID.

## Layout

| Path | What it is |
|---|---|
| `editions/YYYY-MM-DD.md` | One readable page per edition |
| `INDEX.md` | Every item ID with title, edition and confidence |
| `data/editions/`, `data/items/` | Raw documents exactly as stored in the artifact database |
| `site/signal-desk.html` | Source of the artifact page (reads the database; contains no news) |
| `prompts/signal-desk-edition.md` | The instructions the scheduled task follows each run |
| `scripts/export_archive.py` | Turns a database export into the files above |

## How it runs

1. A scheduled Claude task fires at 08:00 on Sundays and Thursdays and researches the edition.
2. It writes the items, the edition and the counters to the artifact's database in one atomic batch. The page updates by itself.
3. It exports the database to a temporary folder, runs `scripts/export_archive.py`, then commits and pushes to this repository.

The task only runs while the Claude desktop app is open on the owner's Mac. If the app is closed, the run happens
on next launch, or an edition can be missing.

## Data model

- `items/<ID>`: `id, prefix, n, edition, order, lang, tags[], when, confidence, title, summary, take, opportunity?, human?, sources[{label,url}]`
- `editions/<date>`: `date, no, kind, count, headline, lead, quiet[], rejected[{claim,why}]`
- `meta/counters`: one integer per prefix, plus `editionNo` and `lastEdition`

## Honesty rules the writer follows

- A claim is labeled **Confirmed** only after a primary source was opened. Search snippets never qualify.
- Viral or contradictory claims go to "Checked and not published" instead of the feed.
- Fields with nothing verified are listed as "Quiet", not padded.
- Stories about Anthropic are flagged, because Anthropic makes the writer.
- A "Needs a human" line appears when a person has to decide, verify, test or authorize something.
