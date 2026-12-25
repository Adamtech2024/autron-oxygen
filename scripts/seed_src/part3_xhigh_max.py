"""Seed examples: xhigh (1) and max (1) — the long-reasoning style anchors."""

EXAMPLES = []

# =========================================================================== #
# XHIGH  (target 1300-2600 think tokens)
# =========================================================================== #

EXAMPLES.append({
    "id": "xhigh-dashboard-layout-0001",
    "mode": "xhigh",
    "task": "layout_plan",
    "stack": "nextjs-tailwind",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Plan the layout for a usage-analytics dashboard page (\"Overview\") in Next.js + Tailwind: top bar, filter row, "
                "4 KPI tiles, one primary chart, a secondary breakdown table, and an activity feed. Desktop + tablet + mobile. "
                "No full code needed beyond class hints. I want hierarchy, spacing, typography, colour, responsive behaviour, "
                "accessibility and motion."
            ),
        },
        {
            "role": "assistant",
            "content": """## Overview dashboard — layout plan

### 1. Frame and reading order

DOM order equals visual order: header → filter row → KPI row → workspace grid (chart, table, feed).

- **Container:** `mx-auto w-full max-w-screen-2xl px-4 sm:px-6 lg:px-8`, page padding `py-6 lg:py-8`.
- **Top bar:** sticky, `h-14`, `border-b`, `bg-white/95 backdrop-blur`; left: menu button (mobile) + workspace switcher, right: "Docs" link + avatar menu. Mobile shows menu, workspace name, avatar.
- **Keep filters out of the top bar.** Date range, environment and comparison belong to a filter row directly above the data so their scope is unambiguous.
- **Rhythm:** `gap-6` between regions; `p-4 sm:p-5 lg:p-6` inside cards. Cards are never nested.

### 2. Filter row

`flex flex-wrap items-center gap-3` inside `role="group" aria-label="Dashboard filters"`.

| Control | Desktop | Mobile |
| --- | --- | --- |
| Date range (24h / 7d / 30d / 90d / Custom) | Segmented radio group (`fieldset` + visually hidden `legend`, real radio inputs, arrow keys work natively) | Full-width `<select>` |
| Environment (`production`, `staging`, `dev`) | `<select>` with a visible label | Same |
| Compare with previous period | Checkbox styled as a small switch | Inside the Filters sheet |
| Refresh | Icon button (44px) with `aria-label="Refresh data"` | In the Filters sheet |

On mobile the secondary controls collapse into a **Filters** button showing the active count (`Filters · 2`) that opens a bottom sheet; the applied scope is also announced by a polite live region ("Showing last 30 days, production").

### 3. KPI row

`grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4`, built as a `<dl>` with one `<div>` wrapper per tile.

- Label: `text-sm font-medium text-zinc-600`
- Value: `text-3xl font-semibold tracking-tight tabular-nums` (e.g., "1.84M")
- Delta: arrow icon + sign + percentage + "vs previous 30 days" in `text-sm`; colour never carries the meaning alone, and "up is good" is passed per metric (latency up is bad)
- Optional 32px sparkline, `aria-hidden`, 2px stroke
- The whole tile is clickable through one real link stretched with `after:absolute after:inset-0` on a `relative` tile; hover changes border and shadow only

### 4. Workspace grid

`grid grid-cols-1 gap-6 lg:grid-cols-3` with explicit placement so DOM order stays the mobile order:

| Region | Placement | Mobile order |
| --- | --- | --- |
| Primary chart | `lg:col-span-2 lg:col-start-1 lg:row-start-1` | 1 |
| Breakdown table | `lg:col-span-2 lg:col-start-1 lg:row-start-2` | 2 |
| Activity feed | `lg:col-span-1 lg:col-start-3 lg:row-start-1 lg:row-span-2` | 3 |

On `lg+` the feed becomes a right rail spanning chart + table; below `lg` everything stacks in priority order.

### 5. Regions

**Primary chart — "Requests over time"**

- Card header: title `text-base font-semibold`, total `text-sm text-zinc-600`, legend (current = blue line, previous period = dashed zinc line).
- Plot: line/area, 2px stroke, fixed height `h-64 sm:h-80` (no layout shift), horizontal grid lines only, y-axis starts at 0, axis labels `text-xs text-zinc-500`.
- Data colours: primary series blue-600 in light, blue-400 in dark; previous period zinc-400 dashed.
- Accessibility: `role="img"` with a one-sentence `aria-label` summary, plus a "View as table" disclosure rendering the same data in a real table.
- Tooltip: crosshair on hover; the chart is focusable and Left/Right arrows move a cursor, Home/End jump to the ends. The tooltip is `aria-hidden` because the table carries the data.

**Breakdown table — "Top endpoints"**

- Header: title + "View all" link (the only route to the full list).
- Columns: Endpoint (link), Requests (right-aligned, `tabular-nums`), Error rate (right-aligned, inline bar + text label, never a bare colour dot), Avg latency (right-aligned).
- Five rows, sorted by requests descending; the Requests header is a button and carries `aria-sort`.
- Below `sm`: each row becomes a two-line block — endpoint first, the three metrics as a compact `<dl>` below; no horizontal scrolling.

**Activity feed**

- `<ol>` of at most 8 items: icon in a tinted neutral circle, text such as "Deploy v2.4.1 completed", actor, and `<time dateTime="…">` with a relative label.
- New events never inject into an `aria-live` list; a "3 new events" button prepends them on click.
- Footer link "View all activity"; empty state "No activity in this range."

### 6. Tokens

| Role | Light | Dark |
| --- | --- | --- |
| Page background | zinc-50 | zinc-950 |
| Card | white | zinc-900 |
| Border | zinc-200 | zinc-800 |
| Text / muted | zinc-900 / zinc-600 | zinc-50 / zinc-400 |
| Data accent | blue-600 | blue-400 |
| Positive / warning / critical | emerald-700 / amber-700 / red-700 | emerald-400 / amber-400 / red-400 |

- Type: Geist or Inter via `font-sans`; scale `text-xs` (meta, ticks) → `text-sm` (body, table) → `text-base` (card titles) → `text-2xl` (page title) → `text-3xl` (KPI values). Numerals use `tabular-nums`.
- Radius `rounded-xl` for cards, `rounded-lg` for controls. One shadow level, only on interactive tiles.

### 7. States and motion

- **Loading:** per-region skeletons at locked heights, region gets `aria-busy="true"`; never a full-page spinner.
- **Refetch on filter change:** keep previous data at `opacity-60` with a 2px indeterminate bar under the filter row; no flash back to skeletons.
- **Empty workspace:** "No usage yet" with a copyable SDK snippet and a docs link. **Error:** per-card inline alert with Retry.
- Motion: 150–200ms ease-out for hover and the segment thumb; charts do not animate on first paint under `prefers-reduced-motion`; skeletons drop `animate-pulse`; auto-refresh (if enabled, 60s) pauses while a card has focus or hover.

### 8. Accessibility checklist

- Landmarks `header`, `nav`, `main`; skip link to `#main`; exactly one `h1`.
- Every card is a `<section aria-labelledby>` tied to its heading id.
- Focus order matches reading order; `focus-visible:outline-2 outline-offset-2` on every control; 44px targets on mobile.
- Filters: labelled selects, native radios, live summary of the applied scope.
- Charts: `aria-label` summary + data table; deltas and error rates pair colour with an icon or text.
- Contrast spot-check: muted text ≥ 7:1 on both themes; status text on white ≥ 4.5:1; chart lines ≥ 3:1 against the card.

### 9. Deliberately avoided

Sticky filter bars (they steal vertical space on laptops), more than four KPI tiles (density without hierarchy), gradients and drop shadows on every card, multiple accent hues in one chart, and full-width tables on phones.""",
        },
    ],
    "reasoning": """Requirements: an "Overview" usage-analytics dashboard in Next.js + Tailwind with a top bar, filter row, four KPI tiles, one primary chart, a breakdown table, and an activity feed. The deliverable is a plan, not code: hierarchy, spacing, typography, colour, responsive behaviour, accessibility, motion, with class hints only.

Who uses it and what they do: a team lead or developer opens Overview to answer three questions in order — is usage healthy right now, what changed and where, and what should I look at next. The page has to read top-left to bottom-right in that order. KPI tiles answer the first question; the primary chart is the "so what"; the table and feed are drill-down context.

Page frame: dashboards can be wider than marketing pages, but very long lines hurt scanning, so use a fluid container capped at max-w-screen-2xl with px-4 sm:px-6 lg:px-8 and vertical padding py-6 lg:py-8. Sticky top bar at h-14 with a bottom border and a nearly opaque background. Left: hamburger and workspace switcher on mobile, switcher on desktop. Right: docs link and avatar menu. Date range, environment and comparison do NOT go in the top bar: they scope the data region, so they belong in a filter row directly above the data where their scope is obvious. The top bar is for navigation and identity only.

Vertical rhythm: gap-6 (24px) between the four regions and p-4 sm:p-5 lg:p-6 inside cards; composed cards use gap-4 internally. One level of card only, never a card inside a card. Calm spacing is what makes dense dashboards feel designed.

Filter row: a single flex-wrap row inside role=group with aria-label="Dashboard filters". Controls: date range 24h/7d/30d/90d/custom; environment select; a "compare with previous period" toggle; refresh icon button with aria-label. For the date range on desktop I considered a tablist of buttons with aria-pressed, but a real radio group inside a fieldset with a visually hidden legend is better: arrow keys move between segments natively, the selected state is exposed as checked, and styling the labels as segments is trivial. On mobile the segmented control becomes a full-width select, and the secondary controls collapse into a Filters button that shows the active count (Filters · 2) and opens a bottom sheet. The applied scope is summarised in a polite live region ("Showing last 30 days, production") when it changes. Filter state syncs to URL search params so views are shareable and survive reload; that is a class-hint level detail but worth stating. Do not make filters sticky under the top bar; on a 13-inch laptop two sticky bars would eat about 100px of vertical space for little benefit.

KPI row: grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 with gap-4, not four across on tablets because each tile needs room for a label, a big value, and a delta with context. Markup: a dl with one div per tile is semantically "term: value" pairs, screen readers announce label then value. Tile anatomy: label text-sm font-medium text-zinc-600; value text-3xl font-semibold tracking-tight tabular-nums so digits do not jitter as data refreshes; delta row with an arrow icon, sign, percentage, and the muted suffix "vs previous 30 days". Critical nuance: whether "up" is good depends on the metric, so the tone (positive, negative, neutral) is passed per metric rather than derived from the sign — rising latency is bad. Colour must not be the only cue, so the arrow icon and plus/minus sign carry the direction too. Optional 32px sparkline, aria-hidden, 2px stroke, no axis. The tile is clickable as a whole via one real anchor stretched with after:absolute after:inset-0 on a relative article; hover changes only border colour and shadow. Avoid a tooltip-only delta.

Workspace grid: on lg and up, a 3-column grid with gap-6. Primary chart spans columns 1-2 of row 1; the breakdown table spans columns 1-2 of row 2; the activity feed occupies column 3 spanning both rows. DOM order should be chart, table, feed so that on mobile the order is KPIs, chart, table, feed — the right reading priority. With CSS grid's explicit placement (lg:col-start-*, lg:row-start-*) that DOM order is preserved on large screens without duplicating markup. Starting the grid at lg (1024px) rather than xl: at 1024px the chart gets roughly 640px which is plenty, and the feed gets about 300px. Below lg everything stacks full width.

Primary chart card: header with title "Requests over time" text-base font-semibold, a muted total or subtitle, and a legend. Chart choice: line or area chart, 2px stroke, primary series blue-600 in light and blue-400 in dark; previous-period series dashed zinc-400 so the two are distinguishable without colour alone (solid vs dashed). No gradients, horizontal grid lines only, y-axis starts at zero, axis tick labels text-xs muted. Fixed height h-64 sm:h-80 so loading skeletons and data occupy identical space and cause no layout shift. Accessibility is the part teams skip: SVG or canvas charts are invisible to screen readers, so the chart wrapper gets an aria-label that summarises the trend in one sentence, and a "View as table" disclosure renders the same data in a real table. The chart is focusable and Left/Right arrows move a cursor between data points, Home/End jump to the ends, so keyboard users get the same tooltip content as mouse users. The tooltip itself is aria-hidden because the table carries the data; duplicating it in a live region would be noisy. States: skeleton at the same height while loading; inline error with Retry; empty message with a "Change date range" action.

Breakdown table: lives below the chart in the main column, header "Top endpoints" plus a "View all" link. Columns: Endpoint (a real link), Requests right-aligned with tabular-nums, Error rate right-aligned with an inline micro-bar plus a text label (for example "0.8%"), and Avg latency right-aligned. Five rows only, sorted by requests descending; the Requests header is a button and the th carries aria-sort. On small screens four columns will not fit legibly: below sm each row becomes a two-line block with the endpoint on the first line and the three metrics as a compact dl on the second, rather than relying on horizontal scrolling inside the card. Loading rows are skeleton bars; empty and error states sit inside the card.

Activity feed: on lg+ the right rail; on smaller screens full width after the table. An ordered list, since it is chronological with newest first, max 8 items. Each item: icon in a tinted neutral circle (colour not load-bearing), a sentence like "Deploy v2.4.1 completed", actor, and a time element with a relative label and a full ISO datetime. New events must not inject into an aria-live list, that would interrupt screen-reader users mid-sentence; instead keep a "3 new events" button above the list that prepends them on demand. Footer link "View all activity"; empty state "No activity in this range.".

Typography: font-sans with Geist or Inter and system fallbacks. Scale: text-xs for metadata, chart ticks and relative times; text-sm for body, table cells and controls; text-base for card titles; text-2xl for the single h1 "Overview"; text-3xl for KPI values. Only two weights, 400 and 600. Numerals tabular everywhere numbers change in place.

Colour: neutral canvas so data colours do the talking. Light: page zinc-50, card white, border zinc-200, text zinc-900, muted zinc-600. Dark: page zinc-950, card zinc-900, border zinc-800, text zinc-50, muted zinc-400. One data accent, blue-600 light / blue-400 dark, and a neutral zinc-400 for comparison data. Status colours: emerald-700, amber-700, red-700 in light; emerald-400, amber-400, red-400 in dark, used as foreground text on surfaces and paired with an icon or label. Muted text at zinc-600 on white is about 7.7:1 and zinc-400 on zinc-950 about 7.8:1, both comfortably above 4.5:1; chart lines use blue-600 on white at roughly 5.2:1 against the card, above the 3:1 non-text requirement. Define these as semantic tokens (surface, border, text-muted, data-accent, status-good...) so dark mode is a remap rather than a hunt.

Responsive summary: below 640 single column; top bar slim with hamburger; filter row is a select plus a Filters sheet button; KPI tiles one per row; chart h-64; table rows become blocks; feed last. 640 to 1023: KPI 2x2; chart and table full width; feed full width. 1024 and up: KPI 4 across; 3-column workspace grid with the feed as a right rail. 1280 and up: same layout, container stops at max-w-screen-2xl so lines do not stretch infinitely.

States and perceived performance: region-level skeletons, not a full-page spinner. When a filter changes, keep the previous data visible at reduced opacity with a thin indeterminate bar under the filter row instead of flashing back to skeletons; this preserves context and avoids layout jumps. Empty workspace is different from zero in the selected range: for a brand-new workspace show "No usage yet" with a copyable SDK snippet.

Motion: 150 to 200ms ease-out for hover transitions, the segmented thumb, and tooltips. No count-up animations on KPI numbers; they delay reading and annoy on every refresh. Charts do not animate on first paint under prefers-reduced-motion. Skeletons drop animate-pulse under reduced motion. If auto-refresh exists (every 60s), pause it while a card has focus or hover so data does not move under the user, and announce updates only through a polite status line.

Final plan order for the answer: frame and reading order, filter row, KPI row, workspace grid, each region's specifics, tokens, states and motion, accessibility checklist, and what was deliberately avoided. Keep the answer in tables and tight bullets because the user asked for a plan with class hints, not an essay.""",
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["dashboard", "layout-plan", "a11y", "responsive"]},
})

# =========================================================================== #
# MAX  (target 2600-4600 think tokens)
# =========================================================================== #

EXAMPLES.append({
    "id": "max-command-palette-0001",
    "mode": "max",
    "task": "component_build",
    "stack": "react-tailwind-shadcn",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Design and implement a ⌘K command palette for a project-management app in React + Tailwind + shadcn/ui primitives. "
                "It must feel instant, be keyboard-first, and be accessible. Include recent items, grouped results, and async "
                "search with a loading state."
            ),
        },
        {
            "role": "assistant",
            "content": """```tsx
// components/command-palette.tsx
"use client";

import {
  useDeferredValue, useEffect, useId, useMemo, useRef, useState, type KeyboardEvent, type ReactNode,
} from "react";
import { ArrowDown, ArrowUp, CornerDownLeft, Loader2, Search } from "lucide-react";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";

export type CommandGroup = "recent" | "actions" | "pages" | "projects";

export type CommandItem = {
  id: string;
  group: CommandGroup;
  label: string;
  hint?: string;
  keywords?: string;
  icon?: ReactNode;
  run: () => void;
};

const GROUP_ORDER: CommandGroup[] = ["recent", "actions", "pages", "projects"];
const GROUP_LABEL: Record<CommandGroup, string> = {
  recent: "Recent",
  actions: "Quick actions",
  pages: "Pages",
  projects: "Projects",
};

const RECENTS_KEY = "autron:command-recents";
const MAX_RECENTS = 5;
const MIN_REMOTE_QUERY = 2;

type SearchStatus = "idle" | "loading" | "ready" | "error";

function useCommandSearch(query: string, localItems: CommandItem[]) {
  const deferredQuery = useDeferredValue(query);
  const cache = useRef(new Map<string, CommandItem[]>());
  const [remote, setRemote] = useState<{ status: SearchStatus; items: CommandItem[] }>({
    status: "idle",
    items: [],
  });

  useEffect(() => {
    const q = deferredQuery.trim();
    if (q.length < MIN_REMOTE_QUERY) {
      setRemote({ status: "idle", items: [] });
      return;
    }
    const cached = cache.current.get(q);
    if (cached) {
      setRemote({ status: "ready", items: cached });
      return;
    }
    const ctrl = new AbortController();
    setRemote((prev) => ({ status: "loading", items: prev.items })); // keep old rows visible while searching
    const timer = setTimeout(async () => {
      try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`, { signal: ctrl.signal });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data: { id: string; name: string }[] = await res.json();
        const items: CommandItem[] = data.map((p) => ({
          id: `project:${p.id}`,
          group: "projects",
          label: p.name,
          hint: "Project",
          run: () => window.location.assign(`/projects/${p.id}`),
        }));
        cache.current.set(q, items);
        setRemote({ status: "ready", items });
      } catch {
        if (!ctrl.signal.aborted) setRemote({ status: "error", items: [] });
      }
    }, 120);
    return () => {
      clearTimeout(timer);
      ctrl.abort();
    };
  }, [deferredQuery]);

  const localMatches = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return localItems;
    return localItems.filter((it) => `${it.label} ${it.keywords ?? ""}`.toLowerCase().includes(q));
  }, [localItems, query]);

  const remoteItems = query.trim().length >= MIN_REMOTE_QUERY ? remote.items : [];
  return { localMatches, remoteItems, status: remote.status };
}

export function CommandPalette({
  open,
  onOpenChange,
  localItems,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** Static, always-local commands: pages and quick actions. */
  localItems: CommandItem[];
}) {
  const baseId = useId();
  const listboxId = `${baseId}-listbox`;
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const [recentIds, setRecentIds] = useState<string[]>([]);
  const { localMatches, remoteItems, status } = useCommandSearch(query, localItems);

  // Fresh state each time the palette opens.
  useEffect(() => {
    if (!open) return;
    setQuery("");
    setActive(0);
    try {
      const stored: unknown = JSON.parse(localStorage.getItem(RECENTS_KEY) ?? "[]");
      setRecentIds(Array.isArray(stored) ? stored.filter((x): x is string => typeof x === "string") : []);
    } catch {
      setRecentIds([]);
    }
  }, [open]);

  const registry = useMemo(() => new Map(localItems.map((it) => [it.id, it])), [localItems]);
  const isEmptyQuery = query.trim().length === 0;

  const flat = useMemo(() => {
    const recents: CommandItem[] = isEmptyQuery
      ? recentIds.flatMap((id) => {
          const it = registry.get(id);
          return it ? [{ ...it, group: "recent" as const }] : [];
        })
      : [];
    return [...recents, ...localMatches, ...remoteItems];
  }, [isEmptyQuery, recentIds, registry, localMatches, remoteItems]);

  const activeIndex = flat.length === 0 ? -1 : Math.min(active, flat.length - 1);
  const isSearching = status === "loading" && query.trim().length >= MIN_REMOTE_QUERY;
  const optionId = (index: number) => `${baseId}-opt-${index}`;

  function remember(id: string) {
    setRecentIds((prev) => {
      const next = [id, ...prev.filter((x) => x !== id)].slice(0, MAX_RECENTS);
      try {
        localStorage.setItem(RECENTS_KEY, JSON.stringify(next));
      } catch {
        /* storage disabled: recents stay in memory */
      }
      return next;
    });
  }

  function runItem(item: CommandItem) {
    remember(item.id);
    onOpenChange(false);
    item.run();
  }

  function onInputKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActive((i) => Math.min(i + 1, flat.length - 1));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActive((i) => Math.max(i - 1, 0));
    } else if (event.key === "Home") {
      event.preventDefault();
      setActive(0);
    } else if (event.key === "End") {
      event.preventDefault();
      setActive(Math.max(flat.length - 1, 0));
    } else if (event.key === "Enter") {
      event.preventDefault();
      const item = flat[activeIndex];
      if (item) runItem(item);
    } else if (event.key === "Tab") {
      event.preventDefault(); // keep focus in the combobox; Radix still traps it inside the dialog
    }
  }

  useEffect(() => {
    if (!open || activeIndex < 0) return;
    document.getElementById(optionId(activeIndex))?.scrollIntoView({ block: "nearest" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, activeIndex, query, remoteItems.length]);

  const statusText = isSearching
    ? "Searching…"
    : status === "error"
      ? "Project search failed. Showing local results only."
      : flat.length === 0 && query.trim()
        ? `No results for ${query.trim()}`
        : `${flat.length} results available`;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent
        aria-describedby={undefined}
        className="top-[12vh] max-w-xl translate-y-0 gap-0 overflow-hidden rounded-xl border border-zinc-200 bg-white p-0 shadow-2xl data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95 data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=open]:zoom-in-95 motion-reduce:animate-none [&>button]:hidden"
      >
        <DialogTitle className="sr-only">Command palette</DialogTitle>

        <div className="flex items-center gap-3 border-b border-zinc-200 px-4">
          <Search aria-hidden="true" className="size-4 shrink-0 text-zinc-500" />
          <input
            role="combobox"
            aria-expanded="true"
            aria-controls={listboxId}
            aria-autocomplete="list"
            aria-activedescendant={activeIndex >= 0 ? optionId(activeIndex) : undefined}
            aria-label="Search projects, pages and actions"
            placeholder="Search projects, pages and actions…"
            value={query}
            onChange={(event) => {
              setQuery(event.target.value);
              setActive(0);
            }}
            onKeyDown={onInputKeyDown}
            className="h-12 min-w-0 flex-1 bg-transparent text-base text-zinc-900 placeholder:text-zinc-500 focus:outline-none"
          />
          {isSearching && (
            <Loader2 aria-hidden="true" className="size-4 shrink-0 animate-spin text-zinc-500 motion-reduce:animate-none" />
          )}
          <kbd aria-hidden="true" className="hidden rounded border border-zinc-200 px-1.5 py-0.5 font-sans text-[11px] text-zinc-500 sm:inline">
            esc
          </kbd>
        </div>

        <div
          id={listboxId}
          role="listbox"
          aria-label="Results"
          className="max-h-[min(60vh,420px)] overflow-y-auto overscroll-contain p-1.5"
        >
          {flat.length === 0 ? (
            <p className="px-3 py-10 text-center text-sm text-zinc-600">
              {isSearching ? "Searching…" : `No results for “${query.trim()}”. Try a project name or an action.`}
            </p>
          ) : (
            GROUP_ORDER.map((group) => {
              const items = flat.filter((it) => it.group === group);
              if (items.length === 0) return null;
              const labelId = `${baseId}-${group}`;
              return (
                <div key={group} role="group" aria-labelledby={labelId} className="pb-1">
                  <div id={labelId} className="px-2.5 pb-1 pt-2 text-xs font-medium text-zinc-500">
                    {GROUP_LABEL[group]}
                  </div>
                  {items.map((item) => {
                    const i = flat.indexOf(item);
                    const selected = i === activeIndex;
                    return (
                      <div
                        key={item.id}
                        id={optionId(i)}
                        role="option"
                        aria-selected={selected}
                        onPointerMove={() => {
                          if (!selected) setActive(i);
                        }}
                        onClick={() => runItem(item)}
                        className={`flex min-h-11 cursor-pointer items-center gap-3 rounded-lg px-2.5 text-sm ${
                          selected ? "bg-zinc-100 text-zinc-900" : "text-zinc-700"
                        }`}
                      >
                        <span aria-hidden="true" className="flex size-4 shrink-0 items-center justify-center text-zinc-500">
                          {item.icon}
                        </span>
                        <span className="min-w-0 flex-1 truncate">{item.label}</span>
                        {item.hint && <span className="hidden shrink-0 text-xs text-zinc-500 sm:inline">{item.hint}</span>}
                      </div>
                    );
                  })}
                </div>
              );
            })
          )}
        </div>

        <div aria-hidden="true" className="flex items-center gap-4 border-t border-zinc-200 px-4 py-2 text-xs text-zinc-500 max-sm:hidden">
          <span className="inline-flex items-center gap-1">
            <ArrowUp className="size-3" />
            <ArrowDown className="size-3" />
            Navigate
          </span>
          <span className="inline-flex items-center gap-1">
            <CornerDownLeft className="size-3" />
            Open
          </span>
          <span className="ml-auto">Actions and pages filter instantly; projects search as you type</span>
        </div>
        <p role="status" aria-live="polite" className="sr-only">
          {statusText}
        </p>
      </DialogContent>
    </Dialog>
  );
}
```

```tsx
// app/(app)/command-provider.tsx — mount once in the authenticated layout
"use client";

import { useEffect, useState } from "react";
import { CommandPalette, type CommandItem } from "@/components/command-palette";

export function CommandProvider({ localItems }: { localItems: CommandItem[] }) {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key.toLowerCase() === "k" && (event.metaKey || event.ctrlKey) && !event.altKey && !event.shiftKey) {
        event.preventDefault();
        setOpen((value) => !value);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  return <CommandPalette open={open} onOpenChange={setOpen} localItems={localItems} />;
}
```

**How it is put together**

- **Never empty, never blocked.** Pages and actions are local and filtered synchronously on every keystroke, so the list updates in the same frame. Remote project search runs on a `useDeferredValue` copy of the query with a 120ms debounce, an `AbortController` per request, and a small query cache. While a remote search is in flight, the previous project rows stay visible with a spinner in the search row — no flicker, no layout jump.
- **Keyboard model.** ⌘K / Ctrl+K toggles from anywhere (Cmd+Shift+K is left alone for other apps). Radix Dialog supplies the focus trap, Escape, overlay click and focus restore; the input is the first focusable element so it is focused on open. ↑/↓ move, Home/End jump, Enter runs, Tab is held in the input, and the active option is scrolled into view with `block: "nearest"`.
- **ARIA combobox pattern.** `role="combobox"` + `aria-expanded` + `aria-controls` + `aria-activedescendant` on the input, `role="listbox"` with `role="group"` / `aria-labelledby` sections, and `role="option"` + `aria-selected` on rows. The option ids come from `useId`, so two palettes on one page never collide. A single polite live region reports loading, errors, the result count or "No results for …"; individual keystrokes do not spam announcements. The dialog has a visually hidden `DialogTitle`, and Escape is shown in the UI as a kbd hint.
- **Recents.** Stored as ids in `localStorage` (max 5, most recent first). When the query is empty they form the first group; ids that no longer resolve to a local command are silently skipped. `localStorage` access is wrapped in try/catch for private mode.
- **Motion and polish.** The panel is near the top (12vh from the top) so it grows downward instead of re-centering as results arrive; 120ms fade/zoom is disabled under `prefers-reduced-motion`. Rows are 44px tall, active state uses the light grey `bg-zinc-100` fill plus `aria-selected`, and group headings and hints are muted.
- **Performance.** Lazy-load the provider with `next/dynamic(..., { ssr: false })` and preload it on idle or when the "Search…" trigger is hovered/focused, so the palette code is not in the initial bundle. The global shortcut listener exists once, at the provider level.

**Usage sketch**

```tsx
const localItems: CommandItem[] = [
  { id: "action:new-project", group: "actions", label: "New project", keywords: "create add", icon: <Plus />, run: () => router.push("/projects/new") },
  { id: "page:settings", group: "pages", label: "Settings", icon: <Settings />, run: () => router.push("/settings") },
];
// In the authenticated layout:
<CommandProvider localItems={localItems} />
// GET /api/search?q=term -> [{ "id": "prj_123", "name": "Beacon redesign" }]
```""",
        },
    ],
    "reasoning": """Let me pin down what "feels instant, keyboard-first, and accessible" actually requires before touching code, because each of those words rules out a common shortcut.

Feels instant. For a command palette, perceived latency comes from three places: open latency (is the panel on screen in the same frame as the shortcut?), list latency (does the highlighted row keep up with typing?), and result latency (does the user see anything change while the network is slow?). Opening should be a single state flip that mounts a light tree; the input must receive focus synchronously so the user can start typing immediately. List filtering over local commands should be synchronous and cheap. Network results must never block or empty the list: the static commands are always there, and remote rows either persist from the previous query while loading or appear when they arrive. That is the difference between a palette that feels alive and one that flashes a skeleton on every keystroke.

Keyboard-first. The user should never need the mouse: open with Cmd+K or Ctrl+K from anywhere, type, move with arrows, add Home/End, run with Enter, dismiss with Escape, and close by clicking the overlay if they do use a pointer. The shortcut should work while focus is inside a text field, because people open the palette mid-thought while typing elsewhere. Tab should not walk out of the input into some other focusable element; the palette is a single-control surface and the input keeps focus the whole time it is open. Enter with no results must be a no-op, not an error.

Accessible. The right lens is the WAI-ARIA combobox pattern with a listbox popup, because a search field that controls a list of options is exactly what that pattern describes. The input carries role=combobox, aria-expanded, aria-controls pointing at the listbox, aria-autocomplete=list, and aria-activedescendant pointing at the currently highlighted option; DOM focus never leaves the input while aria-activedescendant moves. The listbox contains groups (role=group with aria-labelledby pointing at the group heading) and options (role=option with aria-selected). A visually hidden polite live region reports status: searching, result count, no results, and remote failure. Without it a screen reader user typing and hearing silence has no idea whether anything matched. But it must report the result count once per settled query, not every row, or it becomes noise. For the dialog shell, the focus trap, Escape handling, aria-modal semantics and focus restore on close are exactly what Radix Dialog already gives us through shadcn, and the only thing it requires is a DialogTitle, which can be visually hidden since the input label is the visible affordance. Trying to hand-roll the modal semantics on top of a plain fixed div would add risk for no benefit.

Composing the pieces. State: query (string), active index, recents list, and remote search state. Opening the palette resets query and active and reloads recents from localStorage so changes from another tab show up. Recents are stored as ids, capped at five, and resolved against the registry of local commands when the query is empty; ids that no longer exist are skipped silently. That avoids storing stale labels or closures.

Local versus remote. There are two classes of result. Pages and quick actions are a static registry passed in as localItems: filtering them is a substring match over label plus optional keywords, done synchronously during render with useMemo on the live query. Projects, documents and other entities live on the server and are fetched from /api/search?q=. The palette filters local commands on the live query so the list reacts in the same frame, while the network call keys off a deferred copy of the query so React can keep typing responsive; on top of that I add a 120ms debounce so a fast typist does not fire a request per keystroke. Each request gets an AbortController; when the deferred query changes, the cleanup clears the timer and aborts the in-flight request. That solves two problems at once: stale responses can never win a race, and abandoned requests are cancelled. Requests only start at two or more characters, which avoids a meaningless round-trip for one letter and keeps the empty-query palette fully local. A Map cache keyed by the trimmed query makes backspacing and repeated searches instant. While loading, the previous remote rows stay on screen rather than being cleared; a small spinner appears in the input row, and when the first real results replace them the layout barely moves. If the request fails, the palette still works with local results and the status line mentions the failure.

Grouping and ordering. With an empty query the palette shows Recent first, then all quick actions and pages. With a query, Recent disappears, local matches come first (actions then pages), and remote project results come last. Groups with no items are omitted entirely so no empty headings appear. The groups are rendered in a fixed order from the flat array; inside the render each item's index is looked up with flat.indexOf(item), which is fine for the tens of items a palette shows and avoids a mutable counter during render. Every item gets an id derived from useId plus its index, so both the DOM and aria-activedescendant stay in sync even with two palettes mounted. Keys use the stable item id, not the index.

Active index details. Typing resets the active row to the first item. When the list grows or shrinks asynchronously, the effective index is clamped to the last item so Enter can never fire on a stale row; when the list is empty the index is -1 and aria-activedescendant is omitted. Arrow navigation calls preventDefault so the caret does not move in the input; Home and End jump to the ends. Each time the active index or the list length changes, the active option is scrolled into view with block: nearest, which keeps it visible in the max-height list without yanking the page. Pointer movement over a row updates the active index so mouse and keyboard share one highlight; that is the expected behaviour and it does not fight scrolling because it only reacts to actual movement.

Dialog specifics with shadcn. DialogContent renders an overlay, traps focus, closes on Escape and restores focus, which covers the modal requirements. I hide its built-in close button, because a palette does not need an X and it would be an extra tab stop, by targeting the direct child button. I pass aria-describedby={undefined} to avoid Radix emitting a missing-description warning; the hidden DialogTitle provides the accessible name. The panel is positioned near the top rather than vertically centred: a centered panel re-centres as results arrive and the list grows, which makes the input jump under the user's eyes; anchoring at 12vh keeps the input still and lets the list expand downward. The max height is min(60vh, 420px) with overflow-y auto and overscroll-contain so scrolling the list does not chain to the page behind.

Visual design. One surface: white panel, zinc-200 border, rounded-xl, shadow-2xl, 12px top offset. The input row is 48px tall with a search icon, borderless input, spinner slot, and an Esc keycap hint hidden on phones. Rows are at least 44px tall with a 16px icon, truncated label, optional right-aligned hint hidden on small screens and a muted group heading. Active state is a zinc-100 fill, readable text, with aria-selected carrying the real state. Hover is not used to imply selection, pointermove sets the same active state. Enter animation is a 120ms fade plus slight zoom from tailwindcss-animate with reduced-motion opting out entirely. The footer shows arrow, enter and esc hints inside an aria-hidden container since they are purely visual, plus a one-line note about local versus remote behaviour. No gradients, no glow, no accent colour competing with the text.

Focus and keyboard edge cases. The input is the only tabbable element inside the panel once the X is hidden, so Radix's trap keeps Tab inside but Tab would otherwise leave the input; I preventDefault on Tab so focus stays put. Escape is handled by Radix and our onOpenChange closes and restores focus. Clicking the overlay closes the palette through Radix. The global shortcut toggles: pressing Cmd+K while open closes it, matching editor conventions. I require no Shift and no Alt so Cmd+Shift+K stays free for other tools. The key check uses event.key.toLowerCase() so it works with Caps Lock and different layouts, and it runs in the capture-free window listener at the provider level so it fires regardless of which element has focus. preventDefault stops the browser's own Cmd+K behaviour (focusing the address bar search in some browsers). The listener is added once per provider mount, not per palette open.

Accessibility audit against the pattern before writing code: combobox has an accessible name via aria-label and expanded state; controls and active descendant ids are consistent; listbox has a label and options have aria-selected; active option is visible in the scroll container; status changes are announced politely; the dialog has a title; focus is visible as the caret and the input's borderless look is acceptable because focus is placed programmatically on open and the highlighted row plus caret make the state obvious; touch targets are 44px; the escape hint and footer hints are hidden from assistive tech; recents persist across sessions; no result state gives the user a next step. Motion respects prefers-reduced-motion. Colour is not the only state cue because aria-selected and the active fill work together and the spinner has a text status equivalent.

Now write the code: a typed CommandItem, a useCommandSearch hook with deferred query, debounce, abort and cache, the palette component with the combobox input, grouped listbox, recents, keyboard handler, scroll into view, status region and footer, then the provider with the global shortcut, followed by notes on the architecture, ARIA mapping, performance and a usage sketch. Keep the code complete: every import present, no ellipses, consistent types, and the class names valid Tailwind.""",
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["command-palette", "combobox", "async", "shadcn"]},
})
