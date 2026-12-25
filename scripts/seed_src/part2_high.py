"""Seed examples: high (2) — target 600-1300 think tokens."""

EXAMPLES = []

EXAMPLES.append({
    "id": "high-datatable-0001",
    "mode": "high",
    "task": "component_build",
    "stack": "react-tailwind-shadcn",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Build a reusable `<DataTable>` for React + Tailwind + shadcn/ui primitives (Table, Input, Button) that supports "
                "client-side sorting on a column, text filtering, a loading skeleton, an empty state and a mobile card fallback. "
                "Keep it dependency-light (no TanStack Table)."
            ),
        },
        {
            "role": "assistant",
            "content": """```tsx
// components/data-table.tsx
"use client";

import { useId, useMemo, useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";

export type Column<T> = {
  key: string;
  header: string;
  sortable?: boolean;
  /** Primitive used for sorting + filtering. Defaults to (row as any)[key]. */
  value?: (row: T) => string | number | null | undefined;
  /** Custom cell renderer. Defaults to the stringified value. */
  cell?: (row: T) => ReactNode;
  /** Column promoted to the card title below `md`. Defaults to the first column. */
  primary?: boolean;
};

type SortState = { key: string; dir: "asc" | "desc" } | null;
const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: "base" });

function rawValue<T>(row: T, col: Column<T>) {
  return col.value ? col.value(row) : ((row as Record<string, unknown>)[col.key] as string | number | null | undefined);
}

function displayValue<T>(row: T, col: Column<T>): ReactNode {
  if (col.cell) return col.cell(row);
  const v = rawValue(row, col);
  return v == null || v === "" ? "—" : String(v);
}

type DataTableProps<T> = {
  data: T[];
  columns: Column<T>[];
  getRowId: (row: T) => string;
  isLoading?: boolean;
  filterPlaceholder?: string;
  emptyMessage?: string;
};

export function DataTable<T>({
  data, columns, getRowId, isLoading = false, filterPlaceholder = "Filter…", emptyMessage = "Nothing here yet.",
}: DataTableProps<T>) {
  const filterId = useId();
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<SortState>(null);

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase();
    const filtered = q
      ? data.filter((row) => columns.some((col) => String(rawValue(row, col) ?? "").toLowerCase().includes(q)))
      : data;
    if (!sort) return filtered;
    const col = columns.find((c) => c.key === sort.key);
    if (!col) return filtered;
    const dir = sort.dir === "asc" ? 1 : -1;
    return [...filtered].sort((a, b) => {
      const av = rawValue(a, col);
      const bv = rawValue(b, col);
      if (av == null && bv == null) return 0;
      if (av == null) return 1; // nulls always last, regardless of direction
      if (bv == null) return -1;
      const cmp = typeof av === "number" && typeof bv === "number" ? av - bv : collator.compare(String(av), String(bv));
      return dir * cmp;
    });
  }, [data, columns, query, sort]);

  function toggleSort(key: string) {
    setSort((prev) => (prev?.key === key ? { key, dir: prev.dir === "asc" ? "desc" : "asc" } : { key, dir: "asc" }));
  }

  const primary = columns.find((c) => c.primary) ?? columns[0];
  const secondary = columns.filter((c) => c !== primary);

  return (
    <section aria-label="Data table" aria-busy={isLoading} className="space-y-4">
      <div className="flex flex-wrap items-center gap-3">
        <label htmlFor={filterId} className="sr-only">Filter table</label>
        <Input
          id={filterId}
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={filterPlaceholder}
          disabled={isLoading}
          className="max-w-xs"
        />
        {query && !isLoading && (
          <Button variant="ghost" size="sm" onClick={() => setQuery("")}>Clear filter</Button>
        )}
        <p aria-live="polite" className="ml-auto text-sm text-zinc-600">
          {isLoading ? "Loading…" : `${rows.length} of ${data.length} results`}
        </p>
      </div>

      {isLoading ? (
        <>
          <span className="sr-only">Loading…</span>
          <div className="space-y-3" aria-hidden="true">
            {Array.from({ length: 5 }, (_, i) => (
              <div key={i} className="h-10 w-full animate-pulse rounded-md bg-zinc-100 motion-reduce:animate-none" />
            ))}
          </div>
        </>
      ) : rows.length === 0 ? (
        <div className="rounded-lg border border-dashed border-zinc-300 px-6 py-12 text-center">
          <p className="text-sm font-medium text-zinc-900">
            {query ? `No results for “${query}”` : emptyMessage}
          </p>
          {query && (
            <Button variant="outline" size="sm" className="mt-3" onClick={() => setQuery("")}>Clear filter</Button>
          )}
        </div>
      ) : (
        <>
          {/* md+ : semantic table */}
          <div className="hidden rounded-lg border md:block">
            <Table>
              <caption className="sr-only">Sorted and filtered results</caption>
              <TableHeader>
                <TableRow>
                  {columns.map((col) => {
                    const active = sort?.key === col.key;
                    return (
                      <TableHead
                        key={col.key}
                        aria-sort={col.sortable ? (active ? (sort!.dir === "asc" ? "ascending" : "descending") : "none") : undefined}
                      >
                        {col.sortable ? (
                          <button
                            type="button"
                            onClick={() => toggleSort(col.key)}
                            className="-mx-2 inline-flex items-center gap-1.5 rounded px-2 py-1 font-medium transition-colors hover:text-zinc-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900"
                          >
                            {col.header}
                            <span aria-hidden="true" className="text-xs text-zinc-500">
                              {active ? (sort!.dir === "asc" ? "▲" : "▼") : "↕"}
                            </span>
                          </button>
                        ) : (
                          col.header
                        )}
                      </TableHead>
                    );
                  })}
                </TableRow>
              </TableHeader>
              <TableBody>
                {rows.map((row) => (
                  <TableRow key={getRowId(row)}>
                    {columns.map((col) => (
                      <TableCell key={col.key}>{displayValue(row, col)}</TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>

          {/* < md : cards built from the same derived rows */}
          <ul className="space-y-3 md:hidden">
            {rows.map((row) => (
              <li key={getRowId(row)} className="rounded-lg border border-zinc-200 p-4">
                <p className="font-medium text-zinc-900">{displayValue(row, primary)}</p>
                <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
                  {secondary.map((col) => (
                    <div key={col.key} className="contents">
                      <dt className="text-zinc-600">{col.header}</dt>
                      <dd className="text-right text-zinc-900">{displayValue(row, col)}</dd>
                    </div>
                  ))}
                </dl>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
```

```tsx
// usage
const columns: Column<Project>[] = [
  { key: "name", header: "Project", sortable: true, primary: true },
  { key: "owner", header: "Owner", sortable: true },
  { key: "budget", header: "Budget", sortable: true, value: (p) => p.budget, cell: (p) => `$${p.budget.toLocaleString()}` },
];

<DataTable data={projects} columns={columns} getRowId={(p) => p.id} isLoading={isPending} emptyMessage="No projects yet." />
```

**Design notes**

- **State model:** filtering then sorting happens in one `useMemo` on a copy of the data; the source array is never mutated. `query` and `sort` stay internal — callers rarely need to persist them.
- **Sorting:** numbers compare numerically, strings through one shared `Intl.Collator({ numeric: true, sensitivity: "base" })` so "Item 2" precedes "Item 10". `null`/`undefined` always sink to the bottom.
- **Accessibility:** `aria-sort` lives on sortable `<th>` cells only; the header is a real `<button>` with an `aria-hidden` arrow, so the sort state is announced once. The search input has a label via `useId`, and the polite live region reports "X of Y results" instead of announcing every row.
- **States:** `aria-busy` plus an sr-only "Loading…" for skeletons; "no data" and "no matches" are separate empty states, and the latter names the query and offers a recovery action.
- **Responsive:** the table is hidden below `md`, where each row becomes a card with the primary column as its title and the rest as a `<dl>`; both views share the same derived rows. No horizontal scroll container is needed.""",
        },
    ],
    "reasoning": (
        "Scope: a reusable DataTable for small-to-medium client-side datasets without TanStack. Requirements: single-column "
        "sorting with an asc-to-desc toggle, text filtering across all columns, a loading skeleton, an empty state that "
        "distinguishes 'no data' from 'no matches', and a mobile card fallback below md.\n\nAPI: columns are {key, header, "
        "sortable?, value?, cell?, primary?}. value(row) returns the primitive used for sorting and filtering so filtering "
        "never depends on rendered markup; cell(row) renders custom content; primary marks the column that becomes the card "
        "title on small screens, defaulting to the first column. Data arrives via data and getRowId. Query and sort stay "
        "internal state because callers rarely persist them.\n\nDerivation: one useMemo filters first (trimmed, "
        "case-insensitive substring over the stringified value) then sorts a copy, never mutating data. Sorting compares "
        "numerically when both values are numbers, otherwise one shared module-level Intl.Collator with numeric: true and "
        "sensitivity: 'base' so labels like 'Item 2' sort before 'Item 10'. Null or undefined values always go last "
        "regardless of direction. Toggling the active column flips asc/desc; a new column starts ascending.\n\nAccessibility: "
        "real table semantics with a visually hidden caption and th scope='col'. aria-sort goes only on sortable headers: "
        "ascending or descending on the active column, none on the other sortable ones, omitted on plain columns. Each "
        "sortable header wraps a real button; the arrow glyph is aria-hidden because aria-sort already announces the state. "
        "The filter is a labelled search input whose id comes from useId so two tables on a page cannot collide. A single "
        "polite live region reports 'X of Y results' once per change instead of announcing every row. Loading sets aria-busy "
        "on the region, hides the skeleton bars from AT and adds visually hidden 'Loading…' text. Empty states are separate: "
        "no data shows emptyMessage; no matches names the query and offers a Clear filter button. Focus-visible outlines on "
        "the filter, sort buttons and clear actions.\n\nResponsive: from md up the table sits in a bordered container; below "
        "md a ul of cards renders the primary column as the title and the rest as a dl with display:contents wrappers so the "
        "dt/dd pairs stay valid. Rows are derived once and shared.\n\nPolish: skeletons use animate-pulse with "
        "motion-reduce:animate-none; transitions limited to colours. valueOf/displayValue are module-level pure helpers so "
        "the useMemo dependency list (data, columns, query, sort) is honest. Then write the component and a usage snippet."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "val", "tags": ["table", "sorting", "responsive", "shadcn"]},
})

EXAMPLES.append({
    "id": "high-design-tokens-0001",
    "mode": "high",
    "task": "design_tokens",
    "stack": "html-css-js",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Create a small semantic design-token layer for a docs site (light + dark via prefers-color-scheme and a data-theme "
                "override) and show how a button and a card consume the tokens. Plain CSS. Focus on contrast, states, and motion preferences."
            ),
        },
        {
            "role": "assistant",
            "content": """```css
/* tokens.css — components consume only the semantic layer */
:root {
  color-scheme: light dark;

  /* spacing: 4pt scale */
  --space-1: 0.25rem;  --space-2: 0.5rem;  --space-3: 0.75rem; --space-4: 1rem;
  --space-5: 1.25rem;  --space-6: 1.5rem;  --space-8: 2rem;    --space-10: 2.5rem;

  /* shape, type, motion */
  --radius-sm: 0.375rem; --radius-md: 0.625rem; --radius-lg: 1rem;
  --font-sans: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  --text-sm: 0.875rem; --text-base: 1rem; --text-lg: 1.125rem;
  --leading-tight: 1.25; --leading-body: 1.6;
  --duration-fast: 150ms; --duration-base: 200ms;
  --ease-out: cubic-bezier(0.2, 0.7, 0.2, 1);
  --shadow-1: 0 1px 2px rgb(0 0 0 / 0.06), 0 1px 3px rgb(0 0 0 / 0.08);

  /* semantic colour — first value is a static fallback, second follows the used color-scheme */
  --color-bg: #ffffff;            --color-bg: light-dark(#ffffff, #09090b);
  --color-surface: #fafafa;       --color-surface: light-dark(#fafafa, #18181b);
  --color-text: #18181b;          --color-text: light-dark(#18181b, #fafafa);
  --color-text-muted: #52525b;    --color-text-muted: light-dark(#52525b, #a1a1aa);
  --color-border: #d4d4d8;        --color-border: light-dark(#d4d4d8, #27272a);
  --color-border-strong: #71717a; --color-border-strong: light-dark(#71717a, #52525b);
  --color-accent: #1d4ed8;        --color-accent: light-dark(#1d4ed8, #2563eb);
  --color-accent-hover: #1e40af;  --color-accent-hover: light-dark(#1e40af, #1d4ed8);
  --color-on-accent: #ffffff;
  --color-link: #1d4ed8;          --color-link: light-dark(#1d4ed8, #60a5fa);
  --color-focus: #1d4ed8;         --color-focus: light-dark(#1d4ed8, #60a5fa);
}

/* explicit overrides beat the OS preference */
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }

/* ---------------- button ---------------- */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: var(--space-2);
  min-height: 2.75rem; padding: 0 var(--space-5);
  border: 1px solid transparent; border-radius: var(--radius-md);
  font: 600 var(--text-sm) / 1 var(--font-sans); text-decoration: none; cursor: pointer;
  transition:
    background-color var(--duration-fast) var(--ease-out),
    border-color var(--duration-fast) var(--ease-out),
    color var(--duration-fast) var(--ease-out),
    box-shadow var(--duration-fast) var(--ease-out);
}
.btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }
.btn:active:not(:disabled) { transform: translateY(1px); }
.btn:disabled { opacity: 0.55; cursor: not-allowed; }

.btn--primary { background: var(--color-accent); color: var(--color-on-accent); }
.btn--primary:not(:disabled):hover { background: var(--color-accent-hover); }

.btn--secondary { background: var(--color-surface); color: var(--color-text); border-color: var(--color-border-strong); }
.btn--secondary:not(:disabled):hover { background: var(--color-bg); border-color: var(--color-text-muted); }

/* ---------------- card ---------------- */
.card {
  display: grid; gap: var(--space-3);
  padding: var(--space-6); color: var(--color-text);
  background: var(--color-surface);
  border: 1px solid var(--color-border); border-radius: var(--radius-lg);
  box-shadow: var(--shadow-1);
}
.card__title { margin: 0; font-size: var(--text-lg); line-height: var(--leading-tight); letter-spacing: -0.01em; }
.card__body { margin: 0; max-width: 65ch; font-size: var(--text-base); line-height: var(--leading-body); color: var(--color-text-muted); }
.card a { color: var(--color-link); text-underline-offset: 0.18em; }
.card a:hover { text-decoration-thickness: 2px; }

@media (prefers-reduced-motion: reduce) {
  :root { --duration-fast: 0.01ms; --duration-base: 0.01ms; }
  .btn:active:not(:disabled) { transform: none; }
}
```

```html
<article class="card">
  <h3 class="card__title">Publishing your first package</h3>
  <p class="card__body">Everything you need to ship a release, from versioning to <a href="/docs/ci">CI checks</a>.</p>
  <div>
    <a class="btn btn--primary" href="/docs/quickstart">Start the guide</a>
    <button class="btn btn--secondary" type="button">Copy link</button>
  </div>
</article>
```

**Why these choices**

- **Two tiers:** components only ever read semantic tokens (`--color-surface`, `--space-4`, `--duration-fast`); retheming or restyling is a remap in one block, not a search through components.
- **Theming with `light-dark()`:** declaring `color-scheme: light dark` makes every token follow `prefers-color-scheme`, and an explicit `data-theme` simply overrides `color-scheme`. No duplicated dark block that can drift. The static value declared first is a fallback for engines without `light-dark()`.
- **Two accent roles:** `--color-accent` is a *fill* (blue-700 light, blue-600 dark; white text is 6.7:1 and 5.2:1). `--color-link` is *text* (blue-700 light, blue-400 dark; 7.8:1 on the dark background). Using one token for both would fail contrast in one of the two places — blue-600 text on a dark surface is only ~3.5:1, and blue-400 as a button fill fails with white text.
- **Contrast summary:** light — text 17.9:1, muted 7.7:1 on white, white on accent 6.7:1. Dark — text ~19:1, muted 7.8:1 on background, white on accent 5.2:1, focus/link 7.8:1.
- **States:** hover and active only apply to enabled controls (`:not(:disabled)`); focus uses a 2px `outline` with 2px offset so it stays visible around a filled button and survives forced-colors mode; secondary hover changes both background and border, and links get a thicker underline on hover, so no state relies on colour alone.
- **Motion:** transitions cover colour properties only, last 150ms, and collapse under `prefers-reduced-motion: reduce` (0.01ms rather than 0s so `transitionend` still fires).""",
        },
    ],
    "reasoning": (
        "Goal: a token layer for a docs site that stays small, needs no build step, supports light and dark from "
        "prefers-color-scheme plus an explicit data-theme override, and keeps contrast auditable.\n\nTwo tiers. Components "
        "consume only semantic tokens: bg, surface, text, text-muted, border, border-strong, accent, accent-hover, on-accent, "
        "link, focus, plus spacing, radius, type and motion tokens. Spacing follows a 4pt scale; radii are 6/10/16px; the "
        "type scale is small with explicit line-heights; motion has two durations and one ease-out curve.\n\nTheming "
        "mechanics: the least duplication today is color-scheme: light dark on :root plus light-dark(light, dark) per token. "
        "It follows the OS preference automatically and an explicit override is just color-scheme: light or dark under "
        ":root[data-theme='...']. Write a static fallback value before each light-dark() declaration for older engines. That "
        "avoids two duplicated dark blocks that drift apart.\n\nContrast pass, light: bg white, surface zinc-50, text zinc-900 "
        "(about 17.9:1), muted zinc-600 (7.7:1 on white, about 7.4:1 on surface), border zinc-300 decorative, border-strong "
        "zinc-500 for control boundaries (about 4.8:1 on white, above the 3:1 non-text requirement), accent blue-700 #1d4ed8 "
        "(6.7:1 against white and with white text), accent-hover blue-800 darker, link blue-700, focus blue-700 with a 2px "
        "offset so it sits on the surrounding background. Dark: bg zinc-950, surface zinc-900, text zinc-50, muted zinc-400 "
        "(about 7.8:1 on bg, 7.0:1 on surface), border zinc-800, border-strong zinc-600, accent blue-600 #2563eb (white on it "
        "about 5.2:1), accent-hover blue-700, link blue-400 #60a5fa (about 7.8:1 on bg), focus blue-400. The key non-obvious "
        "decision is splitting accent from link: blue-600 as text on a dark surface is only about 3.5:1, and blue-400 as a "
        "button fill fails with white text, so fills and accent text need separate tokens.\n\nComponents: .btn is inline-flex "
        "centred, min-height 2.75rem for a comfortable 44px target, padding inline space-5, radius-md, gap-2, font sm/600, "
        "a 1px transparent border so variants never shift layout, and transitions only on background-color, border-color, "
        "color and box-shadow with duration-fast and ease-out. focus-visible draws a 2px outline in --color-focus with 2px "
        "offset. :active nudges translateY(1px). :disabled uses opacity .55 and cursor not-allowed, and hover/active are "
        "scoped with :not(:disabled) so disabled buttons do not light up. Primary: accent fill with on-accent text; hover "
        "accent-hover. Secondary: surface fill, text colour, border-strong; hover goes to bg and border text-muted. .card: "
        "surface, 1px border, radius-lg, space-6 padding, grid gap-3, shadow token; title lg/tight/tracking -0.01em; body "
        "muted, base size, 1.6 line-height, max-width 65ch; links in --color-link with underline offset and a thicker "
        "underline on hover so hover is not colour-only.\n\nMotion preference: reduce sets both durations to 0.01ms, not 0, "
        "so transitionend still fires, and disables the active translate. Focus uses outline rather than box-shadow so it is "
        "not clipped and survives forced-colors. Then write the CSS, an HTML usage sample, and a short contrast summary."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["design-tokens", "dark-mode", "css-variables"]},
})
