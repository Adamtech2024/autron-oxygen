"""Seed examples: minimal (3), low (3), medium (2).

Every case is written for the smoke set AND as a style reference for the
synthetic generator: realistic requests, complete answers, and reasoning depth
that matches the mode's target band in configs/thinking_modes.json.
"""

EXAMPLES = []

# =========================================================================== #
# MINIMAL  (enable_thinking=false, no reasoning field)
# =========================================================================== #

EXAMPLES.append({
    "id": "min-pricing-card-0001",
    "mode": "minimal",
    "task": "component_build",
    "stack": "html-css-js",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Build a semantic pricing card for a SaaS plan named \"Studio\" priced at $24/month with 5 features. "
                "Plain HTML and CSS only, no libraries. Keep it under 60 lines."
            ),
        },
        {
            "role": "assistant",
            "content": """<article class="plan" aria-labelledby="plan-studio">
  <header>
    <p class="plan__name" id="plan-studio">Studio</p>
    <p class="plan__price"><span class="plan__amount">$24</span><span class="plan__period">/month</span></p>
    <p class="plan__lede">For freelancers shipping client work every week.</p>
  </header>
  <ul class="plan__features">
    <li>Unlimited projects</li>
    <li>Custom domains</li>
    <li>Client hand-off portal</li>
    <li>Priority email support</li>
    <li>10 GB asset storage</li>
  </ul>
  <a class="plan__cta" href="/signup?plan=studio">Choose Studio</a>
</article>

<style>
  .plan {
    --ink: #18181b; --muted: #52525b; --line: #e4e4e7; --accent: #1d4ed8;
    display: grid; gap: 1.25rem; max-width: 22rem; padding: 1.5rem;
    color: var(--ink); background: #fff; border: 1px solid var(--line);
    border-radius: 1rem; font: 1rem/1.5 system-ui, sans-serif;
  }
  .plan__name { font-size: .875rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
  .plan__price { display: flex; align-items: baseline; gap: .25rem; }
  .plan__amount { font-size: 2.5rem; font-weight: 700; letter-spacing: -.02em; line-height: 1; }
  .plan__period { font-size: .875rem; color: var(--muted); }
  .plan__lede { font-size: .9375rem; color: var(--muted); }
  .plan__features { display: grid; gap: .625rem; margin: 0; padding: 0; list-style: none; font-size: .9375rem; }
  .plan__features li { display: flex; gap: .5rem; }
  .plan__features li::before { content: "\\2713"; color: var(--accent); font-weight: 700; }
  .plan__cta {
    display: inline-flex; align-items: center; justify-content: center; min-height: 2.75rem;
    padding: 0 1.25rem; border-radius: .625rem; background: var(--accent); color: #fff;
    font-weight: 600; text-decoration: none; transition: background-color .15s ease;
  }
  .plan__cta:hover { background: #1e40af; }
  .plan__cta:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
</style>

Muted text (#52525b on white) is 7.7:1, the primary CTA is 44px tall with a white-on-blue-700 6.7:1 label, and the checkmark is decorative so colour is never the only signal.""",
        },
    ],
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["pricing", "semantic-html"]},
})

EXAMPLES.append({
    "id": "min-form-values-review-0001",
    "mode": "minimal",
    "task": "design_critique",
    "stack": "react-tailwind-shadcn",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Quick review of three values in a signup form (React + Tailwind): helper text is #9A9A9A on #FFFFFF at 14px; "
                "the \"Continue\" button is 30px tall; focus is indicated only by a colour change. One fix per line."
            ),
        },
        {
            "role": "assistant",
            "content": """1. **Helper text** — #9A9A9A on white is 2.8:1, below the 4.5:1 AA minimum for 14px text: use `text-slate-600` (#475569, 7.6:1) or darker.
2. **Button height** — 30px clears the 24×24px WCAG 2.5.8 minimum but is an awkward touch target: set `min-h-11` (44px) with `px-5`.
3. **Focus** — a colour-only focus cue fails WCAG 1.4.1 (Use of Color) and is easy to miss: add `focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-900` (and a light ring on dark surfaces).""",
        },
    ],
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["contrast", "touch-target", "focus"]},
})

EXAMPLES.append({
    "id": "min-clamp-explain-0001",
    "mode": "minimal",
    "task": "explain",
    "stack": "html-css-js",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": "In one short paragraph: what does `font-size: clamp(1rem, 2.5vw, 1.5rem)` do on an `<h2>`, and when is it better than a media query?",
        },
        {
            "role": "assistant",
            "content": (
                "It makes the `h2` fluid: 1rem (16px) at the small end, 1.5rem (24px) at the large end, and 2.5% of the viewport "
                "width in between — so the heading scales smoothly with the viewport and never drops below 16px or grows past 24px. "
                "Reach for `clamp()` when type should breathe continuously at every width; keep media queries for discrete changes "
                "such as columns, navigation or show/hide, or when a heading must jump to an exact size at a breakpoint."
            ),
        },
    ],
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["typography", "fluid-type"]},
})

# =========================================================================== #
# LOW  (enable_thinking=true, target 30-180 think tokens)
# =========================================================================== #

EXAMPLES.append({
    "id": "low-switch-accessible-0001",
    "mode": "low",
    "task": "component_build",
    "stack": "react-tailwind-shadcn",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": "Write a controlled React + Tailwind switch component with proper ARIA and a visible focus ring. No libraries beyond React.",
        },
        {
            "role": "assistant",
            "content": """```tsx
import { useId } from "react";

type SwitchProps = {
  label: string;
  description?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  disabled?: boolean;
};

export function Switch({ label, description, checked, onChange, disabled = false }: SwitchProps) {
  const id = useId();
  const descId = `${id}-desc`;
  const state = checked ? "checked" : "unchecked";

  return (
    <div className="flex items-start gap-3">
      <button
        id={id}
        type="button"
        role="switch"
        aria-checked={checked}
        aria-describedby={description ? descId : undefined}
        disabled={disabled}
        onClick={() => onChange(!checked)}
        data-state={state}
        className="relative inline-flex h-6 w-11 shrink-0 items-center rounded-full border-2 border-transparent bg-zinc-300 transition-colors duration-150 ease-out hover:bg-zinc-400 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900 disabled:cursor-not-allowed disabled:opacity-50 data-[state=checked]:bg-blue-700 motion-reduce:transition-none"
      >
        <span
          aria-hidden="true"
          data-state={state}
          className="pointer-events-none block size-5 translate-x-0.5 rounded-full bg-white shadow-sm transition-transform duration-150 ease-out data-[state=checked]:translate-x-[1.375rem] motion-reduce:transition-none"
        />
      </button>
      <div className="grid gap-0.5">
        <label htmlFor={id} className="text-sm font-medium leading-6 text-zinc-900">
          {label}
        </label>
        {description && (
          <p id={descId} className="text-sm leading-5 text-zinc-600">
            {description}
          </p>
        )}
      </div>
    </div>
  );
}
```

Usage: `<Switch label="Email notifications" description="Weekly digest every Monday." checked={on} onChange={setOn} />`.

Why it holds up: the native button gives Space/Enter and disabled semantics for free, `role="switch"` + `aria-checked` exposes state, the knob moves so state is not colour-only, and the 44×24px track keeps the touch target comfortable.""",
        },
        {
            "role": "user",
            "content": "Make it work with react-hook-form's Controller without changing the component API.",
        },
        {
            "role": "assistant",
            "content": """`Controller` passes `value` and `onChange` straight through, so wrap it:

```tsx
import { Controller, useForm } from "react-hook-form";
import { Switch } from "./switch";

function SettingsForm() {
  const { control, handleSubmit } = useForm<{ notifications: boolean }>({
    defaultValues: { notifications: true },
  });

  return (
    <form onSubmit={handleSubmit(console.log)}>
      <Controller
        name="notifications"
        control={control}
        render={({ field }) => (
          <Switch
            label="Email notifications"
            checked={field.value}
            onChange={field.onChange}
            disabled={field.disabled}
          />
        )}
      />
      <button type="submit" className="mt-4 min-h-11 rounded-lg bg-zinc-900 px-4 text-sm font-semibold text-white">
        Save
      </button>
    </form>
  );
}
```

Pass `field.value` (a boolean) rather than `field.value ?? false`, and forward `field.disabled` so the label and description dim together with the control.""",
        },
    ],
    "reasoning": (
        "Controlled React switch, Tailwind only, accessible. Use a native <button type=\"button\" role=\"switch\" "
        "aria-checked> so Space/Enter and disabled behaviour come for free; no hidden checkbox to fake. Label association via "
        "useId + <label htmlFor>, optional description wired with aria-describedby. The 44x24px track gives a comfortable "
        "target. The knob translates instead of only changing colour, so state is never colour-only. Focus ring uses "
        "focus-visible with an offset so it survives on any background. Motion: transition on colours and transform, knocked "
        "out under prefers-reduced-motion. For react-hook-form, keep the API and wrap with Controller."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["switch", "aria", "multi-turn"]},
})

EXAMPLES.append({
    "id": "low-grid-overflow-debug-0001",
    "mode": "low",
    "task": "responsive_debug",
    "stack": "html-css-js",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "At 360px wide my page still scrolls sideways. The wrapper uses:\n\n"
                "```css\n.page { display: grid; grid-template-columns: 320px 1fr; gap: 24px; padding: 0 24px; }\n```\n\n"
                "The second column contains an image and a `<pre>` holding a long unbroken code line. "
                "Name the two causes and give the smallest fix."
            ),
        },
        {
            "role": "assistant",
            "content": """**Causes**

1. **The fixed track plus padding already exceeds 360px.** `320px + 24px gap + 24px + 24px padding = 392px` before the second column gets any space, so the grid is wider than the viewport on its own.
2. **Grid items default to `min-width: auto`.** The `1fr` column cannot shrink below its content's min-content width, and the longest unbroken line in the `<pre>` (plus the image's intrinsic width) sets that floor, so the column pushes the page wider.

**Smallest fix**

```css
.page {
  display: grid;
  grid-template-columns: minmax(0, 1fr); /* stack on small screens */
  gap: 16px;
  padding: 0 16px;
}
.page > * { min-width: 0; }               /* let grid children shrink */
pre { overflow-x: auto; }                  /* scroll the code, not the page */
img { max-width: 100%; height: auto; }

@media (min-width: 720px) {
  .page { grid-template-columns: minmax(0, 320px) minmax(0, 1fr); gap: 24px; padding: 0 24px; }
}
```

`minmax(0, 1fr)` and `min-width: 0` remove the min-content floor; making the second column a single column below 720px also gives the image room. If the `<pre>` must wrap instead of scroll, swap `overflow-x: auto` for `white-space: pre-wrap; overflow-wrap: anywhere`.""",
        },
    ],
    "reasoning": (
        "Two causes. First arithmetic: the 320px column + 24px gap + 48px padding = 392px > 360px, so overflow exists before "
        "any content. Second: grid items have min-width:auto, so the 1fr column cannot shrink below the min-content width of "
        "the <pre>'s longest unbroken line and the image's intrinsic width; both push the track wider. Fix minimally: one "
        "column below 720px with minmax(0,1fr), min-width:0 on children, overflow-x:auto on pre so code scrolls inside its "
        "box, img max-width:100%; restore the sidebar track at >=720px. Mention pre-wrap + overflow-wrap:anywhere as the "
        "alternative if wrapping is preferred."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["grid", "overflow", "mobile"]},
})

EXAMPLES.append({
    "id": "low-fetch-component-review-0001",
    "mode": "low",
    "task": "code_review",
    "stack": "nextjs-tailwind",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Review this Next.js client component. Give the 3 most important problems and a fix for each.\n\n"
                "```tsx\n\"use client\";\nimport { useEffect, useState } from \"react\";\n\n"
                "export default function Projects() {\n  const [items, setItems] = useState([]);\n"
                "  useEffect(() => {\n    fetch(\"/api/projects\").then((r) => r.json()).then(setItems);\n  }, []);\n"
                "  return <ul>{items.map((p) => <li key={p.id}>{p.name}</li>)}</ul>;\n}\n```"
            ),
        },
        {
            "role": "assistant",
            "content": """1. **No loading, error or empty state.** A blank `<ul>` looks identical whether the request is pending, failed or returned nothing. Track a status union and render a skeleton, an error message with a retry, and a real empty state.
2. **No cleanup and no `r.ok` check.** In development, StrictMode runs the effect twice, and a slow response can resolve after unmount. Use an `AbortController` and check `r.ok` before parsing JSON.
3. **Untyped state.** `useState([])` infers `never[]`, so the array is effectively unusable under `strict`. Type the item and validate the payload shape.

```tsx
"use client";
import { useEffect, useState } from "react";

type Project = { id: string; name: string };
type State =
  | { status: "loading"; items: Project[] }
  | { status: "error"; items: Project[] }
  | { status: "ready"; items: Project[] };

export default function Projects() {
  const [state, setState] = useState<State>({ status: "loading", items: [] });

  useEffect(() => {
    const ctrl = new AbortController();
    (async () => {
      try {
        const res = await fetch("/api/projects", { signal: ctrl.signal });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const items = (await res.json()) as Project[];
        setState({ status: "ready", items });
      } catch {
        if (!ctrl.signal.aborted) setState({ status: "error", items: [] });
      }
    })();
    return () => ctrl.abort();
  }, []);

  if (state.status === "loading") {
    return <p role="status" className="animate-pulse text-sm text-zinc-500 motion-reduce:animate-none">Loading projects…</p>;
  }
  if (state.status === "error") {
    return <p role="alert" className="text-sm text-red-700">Could not load projects. Check your connection and try again.</p>;
  }
  if (state.items.length === 0) {
    return <p className="text-sm text-zinc-600">No projects yet. Create your first one to see it here.</p>;
  }
  return (
    <ul className="divide-y divide-zinc-200">
      {state.items.map((p) => (
        <li key={p.id} className="py-2 text-sm text-zinc-900">{p.name}</li>
      ))}
    </ul>
  );
}
```

If the list does not need client-side interactivity, a Server Component that awaits the query is simpler and ships less JavaScript.""",
        },
    ],
    "reasoning": (
        "Three issues by severity: (1) no loading/error/empty states, so the user cannot tell pending from failed from empty; "
        "(2) fetch has no AbortController and no r.ok check, and StrictMode double-mounts effects, so double requests and "
        "state updates after unmount or late stale responses; (3) useState([]) infers never[] and the payload is unvalidated. "
        "Fix with a discriminated-union status, AbortController cleanup, res.ok before json(), a typed Project. Mention that "
        "a Server Component is the better default if no interactivity is needed. Keep the answer tight."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["fetch", "states", "typescript"]},
})

# =========================================================================== #
# MEDIUM  (target 180-600 think tokens)
# =========================================================================== #

EXAMPLES.append({
    "id": "med-hero-beacon-0001",
    "mode": "medium",
    "task": "component_build",
    "stack": "nextjs-tailwind",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Build a responsive hero section for a developer observability product called \"Beacon\" using Next.js App Router "
                "(server component where possible) + Tailwind. Include: headline, subcopy, primary and secondary CTA, a small trust row, "
                "and one subtle micro-interaction. No stock gradients and no purple."
            ),
        },
        {
            "role": "assistant",
            "content": """```tsx
// app/(marketing)/_components/hero.tsx
import Link from "next/link";

export function Hero() {
  return (
    <section aria-labelledby="hero-title" className="bg-white">
      <div className="mx-auto max-w-6xl px-6 py-20 sm:py-28 lg:px-8 lg:py-36">
        <div className="max-w-3xl">
          <p className="text-sm font-semibold tracking-wide text-emerald-700">
            Observability for teams that ship every day
          </p>
          <h1
            id="hero-title"
            className="mt-4 text-balance text-4xl font-semibold tracking-tight text-zinc-900 sm:text-5xl lg:text-6xl"
          >
            See every slow request before your users do.
          </h1>
          <p className="mt-6 max-w-xl text-pretty text-lg leading-relaxed text-zinc-600">
            Beacon traces requests across your services, links each trace to the deploy that changed it, and points to the
            line of code worth reading first — without a dashboard-building project.
          </p>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:items-center">
            <Link
              href="/signup"
              className="group inline-flex min-h-11 items-center justify-center gap-2 rounded-lg bg-zinc-900 px-5 text-sm font-semibold text-white transition-colors hover:bg-zinc-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900"
            >
              Start free trial
              <svg
                aria-hidden="true"
                viewBox="0 0 16 16"
                fill="none"
                className="size-4 motion-safe:transition-transform motion-safe:duration-150 motion-safe:group-hover:translate-x-0.5"
              >
                <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
            </Link>
            <Link
              href="/docs/quickstart"
              className="inline-flex min-h-11 items-center justify-center rounded-lg border border-zinc-300 bg-white px-5 text-sm font-semibold text-zinc-900 transition-colors hover:bg-zinc-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900"
            >
              Read the quickstart
            </Link>
          </div>
          <dl className="mt-10 flex flex-wrap gap-x-8 gap-y-3 text-sm text-zinc-600">
            <div className="flex gap-1.5">
              <dt className="font-medium text-zinc-900">99.99%</dt>
              <dd>ingest uptime</dd>
            </div>
            <div className="flex gap-1.5">
              <dt className="font-medium text-zinc-900">SOC 2</dt>
              <dd>Type II</dd>
            </div>
            <div className="flex gap-1.5">
              <dt className="font-medium text-zinc-900">4,000+</dt>
              <dd>engineering teams</dd>
            </div>
          </dl>
        </div>
      </div>
    </section>
  );
}
```

**Design notes**

- **Server Component:** no state, effects or handlers, so no `"use client"`; only `next/link` for navigation.
- **Hierarchy:** one left-aligned column capped at `max-w-3xl`; the `h1` is constrained by `text-balance` into two strong lines, and the subcopy stays near a 65-character measure with `max-w-xl`.
- **Colour:** neutral zinc with a single emerald accent (reads as "healthy/uptime" in this domain); emerald-700 is 5.5:1 on white, zinc-600 body copy is 7.7:1, white on zinc-900 is about 17:1.
- **Micro-interaction:** the arrow inside the primary CTA nudges 2px on hover and is disabled under `prefers-reduced-motion` via `motion-safe:`. No transform on the links themselves, so no transition-property conflicts.
- **Responsive:** CTAs stack full-width below `sm` and sit inline from `sm` up; the trust row wraps with `gap-x-8`.
- **Accessibility:** the section is named by the `h1`, the arrow is `aria-hidden`, and link text is descriptive out of context. The trust row uses a `<dl>` so value/label pairs stay associated for screen readers.""",
        },
    ],
    "reasoning": (
        "Goal: sell developer observability, so clarity and proof beat decoration; the audience is engineers who scan a "
        "headline, a proof row and where to click next. No hooks or handlers are needed, so keep it a Server Component and use "
        "next/link. Visual direction: no gradients, no purple; neutral zinc base with one emerald accent that reads as "
        "healthy/uptime. Check contrast: emerald-700 on white about 5.5:1, zinc-600 on white about 7.7:1, white on zinc-900 "
        "about 17:1. Layout: single left-aligned column in max-w-6xl, px-6, vertical rhythm py-20 sm:py-28 lg:py-36. The h1 "
        "uses text-4xl sm:text-5xl lg:text-6xl, font-semibold, tracking-tight, text-balance so it wraps into two lines with a "
        "clean rag; subcopy max-w-xl for roughly 65ch, text-lg leading-relaxed text-pretty; mt-4, mt-6, mt-8, mt-10 spacing "
        "steps. Why no split layout with a product screenshot: no asset was provided and it doubles the component. CTAs: "
        "primary solid zinc-900 with white text, secondary bordered white; both min-h-11 (44px), rounded-lg, px-5, and a "
        "focus-visible outline with 2px offset; flex-col on mobile, row from sm. Micro-interaction: one arrow inside the "
        "primary link nudging 2px with motion-safe:transition-transform and duration-150, gone under reduced motion; skip "
        "scale on the link to avoid two transition utilities fighting over transition-property. Trust row: a dl with three "
        "value/label pairs in zinc-600, no fake company logos. A11y: section aria-labelledby the h1, svg aria-hidden, "
        "descriptive link text. Then write the component and sanity-check classes."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["hero", "server-component", "micro-interaction"]},
})

EXAMPLES.append({
    "id": "med-modal-a11y-audit-0001",
    "mode": "medium",
    "task": "a11y_audit",
    "stack": "vue-nuxt-tailwind",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Audit this Vue 3 modal for accessibility and return a corrected `<script setup>` version.\n\n"
                "```vue\n<template>\n"
                "  <div v-if=\"open\" class=\"fixed inset-0 z-50 flex items-center justify-center bg-black/50\" @click.self=\"emit('close')\">\n"
                "    <div role=\"dialog\" class=\"w-full max-w-md rounded-xl bg-white p-6 shadow-xl\">\n"
                "      <h2 class=\"text-lg font-semibold\">Delete project?</h2>\n"
                "      <p class=\"mt-2 text-sm text-zinc-600\">This action cannot be undone.</p>\n"
                "      <div class=\"mt-6 flex justify-end gap-3\">\n"
                "        <button class=\"rounded-lg px-4 py-2 text-sm\" @click=\"emit('close')\">Cancel</button>\n"
                "        <button class=\"rounded-lg bg-red-600 px-4 py-2 text-sm text-white\" @click=\"emit('confirm')\">Delete</button>\n"
                "      </div>\n"
                "    </div>\n"
                "  </div>\n</template>\n"
                "<script setup lang=\"ts\">\ndefineProps<{ open: boolean }>();\nconst emit = defineEmits<{ close: []; confirm: [] }>();\n</script>\n```"
            ),
        },
        {
            "role": "assistant",
            "content": """**Findings, by severity**

| Severity | Issue | Fix |
| --- | --- | --- |
| P0 | Focus never moves into the dialog, can tab into the page behind it, and is not restored on close | Use native `<dialog>` + `showModal()` (top layer, inert background, focus containment, focus restore) |
| P0 | `role="dialog"` has no accessible name — the `<h2>` is not linked | `aria-labelledby` + `aria-describedby` on the dialog |
| P0 | Background stays reachable for screen readers and the body still scrolls | `showModal()` makes the rest inert; add `overflow-hidden` on `<html>` while open |
| P1 | Escape does nothing; dismissal is mouse-only backdrop click, which is risky for a destructive confirm | Esc handled natively; keep Cancel as the explicit close; drop click-outside for destructive dialogs |
| P1 | No focus-visible styles; safe default focus should land on Cancel, not Delete | `autofocus` on Cancel + `focus-visible:outline-*` on both buttons |
| P1 | Buttons are ~36px tall and the confirm label is vague out of context | `min-h-11`, label it "Delete project" |
| P2 | `open` prop is one-way; parent must manually sync close events | `defineModel<boolean>()` so Esc and buttons share one path |

**Corrected component (native `<dialog>`)**

```vue
<script setup lang="ts">
import { ref, watch, onBeforeUnmount, nextTick } from "vue";

const open = defineModel<boolean>({ default: false });
const emit = defineEmits<{ confirm: [] }>();
const dialog = ref<HTMLDialogElement | null>(null);

watch(open, async (isOpen) => {
  document.documentElement.classList.toggle("overflow-hidden", isOpen);
  await nextTick();
  const el = dialog.value;
  if (!el) return;
  if (isOpen && !el.open) el.showModal();
  if (!isOpen && el.open) el.close();
});

onBeforeUnmount(() => document.documentElement.classList.remove("overflow-hidden"));

function confirm() {
  emit("confirm");
  open.value = false;
}
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="delete-title"
    aria-describedby="delete-desc"
    class="m-auto w-[calc(100%-2rem)] max-w-md rounded-xl bg-white p-6 text-zinc-900 shadow-xl backdrop:bg-black/50"
    @close="open = false"
  >
    <h2 id="delete-title" class="text-lg font-semibold">Delete project?</h2>
    <p id="delete-desc" class="mt-2 text-sm leading-relaxed text-zinc-600">
      This action cannot be undone. All 42 tasks in the project will be removed permanently.
    </p>
    <div class="mt-6 flex justify-end gap-3">
      <button
        type="button"
        autofocus
        class="min-h-11 rounded-lg px-4 text-sm font-medium text-zinc-900 transition-colors hover:bg-zinc-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900"
        @click="open = false"
      >
        Cancel
      </button>
      <button
        type="button"
        class="min-h-11 rounded-lg bg-red-600 px-4 text-sm font-medium text-white transition-colors hover:bg-red-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-700"
        @click="confirm"
      >
        Delete project
      </button>
    </div>
  </dialog>
</template>
```

**Why native `<dialog>` instead of a hand-rolled trap:** `showModal()` puts the dialog in the top layer, makes everything outside it inert for both pointer and assistive tech, closes on Escape, and returns focus to the trigger on close by specification. That removes the trickiest 80 lines of custom code. `@close` fires for Esc and for `close()`, so one handler keeps the `v-model` in sync; `autofocus` on Cancel means Enter or Space on open does the safe thing, and red-600 with white text is 4.8:1.""",
        },
    ],
    "reasoning": (
        "Goal: find what actually breaks for keyboard and screen-reader users, rank by impact, then give the smallest correct "
        "rewrite. Problems in the template: (1) the dialog is a plain div with role=dialog, so focus stays behind the overlay, "
        "Tab walks the page underneath and focus is not restored on close; (2) no accessible name, the h2 is not linked via "
        "aria-labelledby, and the warning paragraph is not wired with aria-describedby; (3) the background is not inert and "
        "body scroll is not locked; click.self is the only dismissal besides the buttons; (4) no focus-visible styles and the "
        "safe default focus for a destructive confirm is Cancel, not nothing; buttons are about 36px tall; the confirm label "
        "is ambiguous out of context; (5) Escape does nothing. Options: hand-roll a focus trap plus keydown listener plus focus "
        "restore, or use native <dialog> with showModal(). Native gives top-layer rendering, an inert background, Escape "
        "handling and focus restore to the previously focused element, with universal support, far less code and fewer bugs. "
        "Choose native dialog. Keep the v-model boolean API with defineModel, watch it to call showModal/close, handle @close "
        "so Esc and buttons share one path, autofocus Cancel, label the dialog with the h2 and describe it with the paragraph, "
        "lock html scroll with overflow-hidden, use min-h-11 buttons, specific label 'Delete project', red-600 with white text "
        "at 4.8:1, visible focus outlines. Do not add click-outside close for a destructive confirm; Esc remains."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["dialog", "focus", "vue"]},
})
