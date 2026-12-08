# DESIGN SYSTEM

Status: **Proposed baseline, pending human approval.** After approval, changes require explicit human approval (PROJECT_RULES.md rule 2). No UI exists yet.

## 1. Principles

1. **Calm and readable.** Writing is the focus; the UI should not compete with the text.
2. **The user stays in control.** Every change is visible and reversible.
3. **Honest.** Warnings and limits are shown plainly; no inflated claims.
4. **Offline and light.** No external fonts, icons, scripts, or images. Everything ships locally.
5. **Accessible by default.** Keyboard use, visible focus, sufficient contrast, no color-only meaning.

## 2. Design tokens (CSS custom properties)

All styling uses these tokens, defined once in `frontend/css/tokens.css`. Contrast ratios below are **to be verified** with a contrast checker in Phase 6 (not yet measured).

### 2.1 Color: light theme

| Token | Value | Use |
|---|---|---|
| `--color-bg` | `#FAFAF7` | Page background |
| `--color-surface` | `#FFFFFF` | Cards, editor, panels |
| `--color-text` | `#1F2933` | Main text |
| `--color-text-muted` | `#52606D` | Secondary text |
| `--color-border` | `#D9DEE3` | Dividers, outlines |
| `--color-primary` | `#2F5D8A` | Primary buttons, links, focus |
| `--color-primary-hover` | `#264B70` | Hover state |
| `--color-on-primary` | `#FFFFFF` | Text on primary |
| `--color-success` | `#2E7D4F` | Accepted, good |
| `--color-warning` | `#9A6700` | Caution, medium risk |
| `--color-danger` | `#B3261E` | Errors, high risk |
| `--color-info` | `#2F5D8A` | Neutral notes |
| `--color-diff-add-bg` | `#DDF3E4` | Inserted text in diff |
| `--color-diff-del-bg` | `#FBE1DF` | Removed text in diff |
| `--color-highlight-issue` | `#FFF1C2` | Issue highlight in editor |

### 2.2 Color: dark theme (COULD, FR-054)

Defined as an override set under `[data-theme="dark"]`. Values to be proposed in Phase 6 and approved then. Not part of the Phase 1 approval.

### 2.3 Typography

| Token | Value |
|---|---|
| `--font-ui` | `system-ui, "Segoe UI", Roboto, Arial, sans-serif` |
| `--font-text` | `Georgia, "Times New Roman", serif` (editor and comparison text) |
| `--font-mono` | `Consolas, "Courier New", monospace` |

Only system fonts are used so the app works offline with no font downloads.

| Style | Size | Weight | Line height |
|---|---|---|---|
| Heading 1 | 1.75rem | 600 | 1.25 |
| Heading 2 | 1.375rem | 600 | 1.3 |
| Heading 3 | 1.125rem | 600 | 1.35 |
| Body | 1rem (16px) | 400 | 1.5 |
| Editor text | 1.125rem | 400 | 1.7 |
| Small / caption | 0.875rem | 400 | 1.4 |

### 2.4 Spacing, radius, elevation

| Token | Value |
|---|---|
| `--space-1` … `--space-6` | 4, 8, 12, 16, 24, 32 px |
| `--radius-sm` / `--radius-md` | 4px / 8px |
| `--shadow-sm` | `0 1px 2px rgba(0,0,0,0.08)` |
| `--shadow-md` | `0 2px 8px rgba(0,0,0,0.12)` |
| Max content width | 1200px |

## 3. Layout

Desktop-first (primary use: laptop browser), responsive down to about 768px.

```
┌──────────────────────────────────────────────────────────────┐
│ Header: app name · document title · Save · Settings          │
├───────────────────────────────┬──────────────────────────────┤
│ Editor (original text)        │ Side panel (tabs)            │
│                               │  • Analysis                  │
│                               │  • Suggestions               │
│                               │  • Vocabulary                │
├───────────────────────────────┴──────────────────────────────┤
│ Status bar: words · sentences · readability · analysis state │
│             · Offline · running locally                      │
└──────────────────────────────────────────────────────────────┘
```

The status bar always includes the offline/local indicator (FR-058) and a save state ("Unsaved changes" / "Saved"). It never shows a fake network status.

Comparison view (full width, replaces the editor area): two columns "Original" and "Suggested", with per-suggestion Accept/Reject controls and a summary bar.

Pages/screens (planned): Editor (main), Comparison, Documents list, Settings, About (includes the usage notice from the Charter).

## 4. Components

| Component | Description | States to design |
|---|---|---|
| Button (primary, secondary, danger) | Rounded rectangle, label text | default, hover, focus, active, disabled, loading |
| Text editor | Large resizable textarea | empty, focused, over-limit |
| Issue badge | Small pill with type label | grammar, repetition, readability, structure |
| Suggestion card | Original snippet, replacement, explanation, confidence, risk flag, Accept/Reject | pending, accepted, rejected, warning |
| Diff text | Inline `<ins>`/`<del>` styling | add, delete, unchanged |
| Metric tile | Number + label (for example "Grade level") | normal, unavailable |
| Tabs | Side panel navigation | active, inactive, focus |
| Toast / banner | Non-blocking messages | info, success, warning, error |
| Modal dialog | Confirmations (accept all, delete document) | open, focus trapped |
| Progress / spinner | For long analysis | indeterminate |
| Empty state | Helpful message when no data | per screen |
| Offline status pill | Static text "Offline · running locally" with a lock icon | always shown |
| Busy overlay | Covers the affected panel only, keeps the editor usable (FR-060) | none / busy / cancelled |
| History list | Version number, source label, timestamp, Restore button | normal, current, confirm-restore |

### 4.1 Confidence and risk display

| Label | Visual | Meaning |
|---|---|---|
| High confidence | Green badge with text "High" | Rule is reliable for this pattern |
| Medium confidence | Amber badge "Medium" | Review recommended |
| Low confidence | Grey badge "Low" | Shown only if the user enables it |
| Meaning risk | Warning icon with text "Check meaning" | Safety checks flagged possible meaning change |

Never convey status by color alone; always include text or an icon with a text label.

## 5. Interaction rules

- Analysis debounce: proposed 600 ms after typing stops; a visible "Analyzing…" indicator appears if it takes longer than 300 ms.
- Nothing in the text is changed without an explicit Accept.
- "Accept all" requires a confirmation dialog.
- Destructive actions (delete document, erase all data) require confirmation.
- Keyboard: Tab order follows visual order; Esc closes dialogs; undo/redo use Ctrl+Z / Ctrl+Y (plus Ctrl+Shift+Z) inside the editor only, and must not fire while focus is in another control; other shortcut keys are optional and must not conflict with browser defaults.
- Restoring an old version always asks for confirmation and states that the current text will be saved as a new version first (FR-059).
- "Create backup now" is a single button in Settings; on success it shows the file name and folder, not just "Done".

## 6. Accessibility (target: WCAG 2.1 AA, verified in Phase 8)

- Text contrast at least 4.5:1 (3:1 for large text and UI boundaries).
- Visible focus outline (2px, `--color-primary`) on all interactive elements.
- Labels for all form controls; `aria-live="polite"` for analysis status updates.
- Do not rely on color alone (see 4.1).
- Respect `prefers-reduced-motion`; motion is minimal anyway.
- Page language set to English (`lang="en"`).

## 7. Content and tone of UI text

- Plain, friendly, non-technical English.
- Use "suggestion" rather than "correction" (we may be wrong).
- Avoid: "bypass", "undetectable", "100% human", "perfect".
- Rewrite feature label in the UI: "Improve writing" (not "Humanize"; see DECISIONS.md DEC-010).
- Always show the limits notice near suggestions: "Suggestions are automatic and may be imperfect. Please review each change."

## 8. What is not allowed without approval

- Adding CSS frameworks (Bootstrap, Tailwind) or JS frameworks.
- Loading fonts, icons, or scripts from the internet.
- Changing the color palette, typography, or layout in section 3.
