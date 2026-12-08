# GLOSSARY

Plain-English definitions of every term used in these documents. If a document uses a term that is not here, that is a documentation bug — report it.

## Project and process

| Term | Meaning |
|---|---|
| **Version 1 (v1)** | The first shippable release: MUST requirements plus whatever SHOULD/COULD items are approved. Not every feature idea belongs in v1. |
| **Phase** | A gated unit of work in the roadmap. Project phases are 1–9 (`PROJECT_CHARTER.md` §7). Build steps 0–11 in `MASTER_BUILD_PROMPT.md` map onto them. |
| **Exit gate** | The checks that must pass before the next phase may start. |
| **MUST / SHOULD / COULD** | MUST = required for v1; SHOULD = important but may slip with approval; COULD = nice to have. |
| **Finding** | An analysis result: a problem located in the text (grammar, repetition, structure, readability, vocabulary). Informational; it does not change text. |
| **Suggestion** | A proposed text replacement with offsets, explanation, confidence, and optional meaning-risk warning. The user accepts or rejects it. |
| **Accepted suggestion** | A suggestion the user has explicitly approved; only these are applied to produce the final text. |
| **Unchanged sentence** | A sentence no rule could safely rewrite; returned with a reason instead of a guess. |
| **Meaning preservation** | The aim that a rewrite must not change facts, names, numbers, quantities, negations, or modality. It is *checked*, not *proven* — the system never claims equivalence. |
| **Protected token / span** | Text that no rule may modify: numbers, dates, names, technical terms, quoted text, URLs, emails, file paths, code. |
| **Meaning risk / "Check meaning"** | A warning shown when a suggestion could change meaning (see `TESTING_STRATEGY.md` §5.6). |

## Architecture

| Term | Meaning |
|---|---|
| **Modular monolith** | One running process, internally split into clear modules with one-way dependencies. The opposite of microservices. |
| **Layer** | A horizontal slice of the app with a fixed responsibility: API → services → core engines, and repositories → SQLite. |
| **API layer (router)** | Receives HTTP, validates input, maps errors, calls a service. Contains no business rules. |
| **Service layer** | Orchestrates a use case (analyze, rewrite, save). No HTTP details. |
| **Core engine** | Pure text-processing code (tokenizer, readability, grammar rules…). No I/O at all, so it is testable without a server or database. |
| **Repository** | The only place that runs SQL. |
| **Rule (rule plug-in)** | One isolated check or transformation with a stable `rule_id`, so it can be tested and disabled on its own. A failing rule is skipped and reported, not fatal. |
| **Chunking** | Splitting large text at paragraph boundaries to bound memory and latency, then mapping offsets back. |
| **Debounce** | Waiting for typing to pause (proposed 600 ms) before calling the API. |
| **Diff** | A word-level list of `equal` / `insert` / `delete` operations between original and revised text. |
| **Code point vs UTF-16 index** | Python indexes strings by Unicode code point; JavaScript indexes by UTF-16 code unit. They differ for emoji and some characters (DEC-021). |
| **WAL** | SQLite write-ahead log mode: better concurrency and crash safety for a local app. |

## Writing-analysis terms

| Term | Meaning |
|---|---|
| **Flesch Reading Ease** | 0–100 readability score; higher is easier. Needs a *syllable estimate*, so it is approximate. |
| **Flesch–Kincaid Grade Level** | US school grade needed to read the text. Also approximate. |
| **Stop word** | Very common word (`the`, `and`, `of`) excluded from repetition and vocabulary checks. |
| **Run-on** | An over-long sentence containing several independent clauses joined weakly. Detected heuristically as "possible". |
| **Passive voice candidate** | A `be` + past-participle pattern. Heuristic, so always labelled "possible". |
| **Contraction expansion** | `don't` → `do not`, used by the "more formal" tone mode. |
| **Wordy phrase** | A longer expression with a shorter equivalent (`in order to` → `to`). |
| **Confidence** | How reliable a rule is for a matched pattern: high / medium / low. |
| **Tone mode** | A named, documented rule set (`formal`, `neutral/plain`). Not a style model. |
| **Regression dataset** | Fixed sample texts with expected findings/suggestions, used to detect behaviour changes. |

## Privacy and security

| Term | Meaning |
|---|---|
| **Offline-first** | After a one-time dependency install, everything works with no network. |
| **Loopback / localhost** | `127.0.0.1` — reachable only from this computer. The server binds here only. |
| **CSP (Content Security Policy)** | A response header that forbids the page from loading external scripts, fonts, and styles. |
| **CSRF** | A malicious website making requests to the local server through the user's browser. Mitigated by a localhost `Origin`/`Host` check and JSON-only state changes. |
| **XSS** | Injected script running in the page via user text. Mitigated by inserting text with `textContent`, never `innerHTML`. |
| **Telemetry** | Automatic usage reporting to a remote server. Forbidden in this project. |
| **Threat model** | The list of realistic attacks for a local single-user app (`SECURITY_PRIVACY.md` §3). |
