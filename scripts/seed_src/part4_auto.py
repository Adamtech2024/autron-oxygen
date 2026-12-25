"""Seed examples: auto (2) — the model must choose an effort level and state it.

`auto` reasoning must start with a line `Effort: <level>` where <level> is one
of minimal/low/medium/high/xhigh/max, and the rest of the reasoning must fit
the chosen level's target band. E13 exercises a cheap task (low); E14
exercises a multi-issue critique with trade-offs (high).
"""

EXAMPLES = []

# =========================================================================== #
# AUTO (effort line + level-appropriate reasoning)
# =========================================================================== #

EXAMPLES.append({
    "id": "auto-breadcrumb-0001",
    "mode": "auto",
    "task": "component_build",
    "stack": "vue-nuxt-tailwind",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Build a small `<Breadcrumb>` component for Nuxt 3 + Tailwind. Props: `items: { label: string; to?: string }[]`. "
                "The last item is the current page (not a link). Collapse the middle on mobile. Keep it under 40 lines."
            ),
        },
        {
            "role": "assistant",
            "content": """```vue
<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{ items: { label: string; to?: string }[] }>();

/** Collapse the middle on narrow screens: first + penultimate + last. */
const collapsed = computed(() => {
  const n = props.items.length;
  if (n <= 3) return { head: props.items.slice(0, -1), tail: [] as typeof props.items };
  return { head: [props.items[0]], tail: props.items.slice(-2) };
});
</script>

<template>
  <nav aria-label="Breadcrumb">
    <ol class="flex flex-wrap items-center gap-1.5 text-sm text-zinc-600">
      <li v-for="(item, i) in collapsed.head" :key="item.label" class="flex items-center gap-1.5">
        <a v-if="item.to" :href="item.to" class="rounded px-1 py-0.5 underline-offset-2 hover:text-zinc-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900">
          {{ item.label }}
        </a>
        <span v-else>{{ item.label }}</span>
        <span aria-hidden="true" class="text-zinc-400">/</span>
      </li>

      <li v-if="items.length > 3" class="sm:hidden">
        <span aria-hidden="true" class="px-1 text-zinc-400">…</span>
        <span class="sr-only">More pages</span>
      </li>
      <li v-for="item in items.slice(1, -2)" :key="item.label" class="hidden items-center gap-1.5 sm:flex">
        <a v-if="item.to" :href="item.to" class="rounded px-1 py-0.5 underline-offset-2 hover:text-zinc-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900">
          {{ item.label }}
        </a>
        <span v-else>{{ item.label }}</span>
        <span aria-hidden="true" class="text-zinc-400">/</span>
      </li>
      <li v-for="(item, i) in collapsed.tail" :key="item.label" class="flex items-center gap-1.5">
        <a v-if="item.to" :href="item.to" class="rounded px-1 py-0.5 underline-offset-2 hover:text-zinc-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zinc-900">
          {{ item.label }}
        </a>
        <span v-else aria-current="page" class="font-medium text-zinc-900">{{ item.label }}</span>
        <span v-if="i < collapsed.tail.length - 1" aria-hidden="true" class="text-zinc-400">/</span>
      </li>
      <li v-if="!collapsed.tail.length" aria-current="page" class="font-medium text-zinc-900">
        {{ items[items.length - 1].label }}
      </li>
    </ol>
  </nav>
</template>
```

`<nav aria-label="Breadcrumb">` with an ordered list is the standard structure; `aria-current="page"` marks the current item and the separators are `aria-hidden` so screen readers do not announce slashes. On screens below `sm`, items between the first and the last two collapse behind an ellipsis (with hidden text for assistive tech). Use Nuxt's `<NuxtLink>` instead of `<a>` if you want client-side navigation — the classes stay the same.""",
        },
    ],
    "reasoning": (
        "Effort: low\n\n"
        "Straightforward component. Semantic structure: nav with aria-label, ordered list, aria-current=page on the last item, separators aria-hidden. "
        "Last item not a link. Mobile: collapsing middle items is the main ask; simplest robust approach is CSS-only — keep first, last two, hide the middle ones with hidden sm:flex and insert an ellipsis li that is sm:hidden. "
        "Avoid JS resize observers. Focus-visible outlines and ≥24px targets via padding. Could use NuxtLink but plain <a> keeps it framework-agnostic; mention NuxtLink."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "val", "tags": ["breadcrumb", "nuxt", "responsive", "auto"]},
})

EXAMPLES.append({
    "id": "auto-checkout-critique-0001",
    "mode": "auto",
    "task": "design_critique",
    "stack": "mixed",
    "language": "en",
    "messages": [
        {
            "role": "user",
            "content": (
                "Critique this mobile checkout page spec and tell me what to fix first. Be specific about severity and the fix.\n\n"
                "Spec:\n"
                "- Form laid out in 3 columns at all widths, including 360px phones.\n"
                "- Field labels are 12px #A1A1AA on white.\n"
                "- The sticky \\\"Pay now\\\" button at the bottom does not show the order total.\n"
                "- Validation errors only appear after the user taps Pay now; fields turn red.\n"
                "- Tapping Pay now shows a spinner inside the button for about 2 seconds, then a toast in the top-right says \\\"Success!\\\" and disappears after 2 seconds.\n"
                "- Card number is a plain text input with no inputmode or autocomplete attributes; expiry and CVC are the same.\n"
                "- There is no cancellation policy or total breakdown visible before paying."
            ),
        },
        {
            "role": "assistant",
            "content": """## Verdict

The flow can technically take a payment, but it loses money and trust in three places: people cannot read their total before committing, they cannot see what went wrong until they press the most consequential button on the page, and the success state is easy to miss. Fixing the first two is cheap and should ship before anything else. The 3-column grid is the thing that breaks the page outright on phones.

## Findings, by severity

| # | Severity | Issue | Why it matters | Fix |
| --- | --- | --- | --- | --- |
| 1 | **P0** | 3-column form at every width, including 360px | Each column gets roughly 90px after padding and gaps. Names, card numbers and addresses truncate or overflow; users mistype card data, which turns directly into failed payments and disputes. | Single column below `sm` (640px). The 3-column grid only applies from `md` up, and only to fields that logically group (expiry + CVC stay side by side on the same row, max two columns). Keep inputs ≥ 44px tall with 16px font so iOS does not zoom on focus. |
| 2 | **P0** | Total is not visible before paying | The user is asked to commit money without seeing the amount, fees or what is being bought. This is a dark-pattern smell and a common reason for cart abandonment. | Sticky footer shows `Pay $84.20` with a line above it for the order summary (subtotal, shipping, tax). "Pay now" button carries the amount: `Pay $84.20`. On mobile, the summary line can be a tappable row that expands the breakdown. |
| 3 | **P0** | Errors only on submit; fields turn red only | Users discover a bad card number only after pressing Pay, and colour-only red fails WCAG 1.4.1. On a phone the first invalid field may be scrolled out of view. | Validate on blur for format (card Luhn, expiry in future, CVC length, email shape) and clear the error on input. On submit, focus and scroll to the first invalid field, disable the Pay button only while the request is in flight (never because of validation, or the user cannot trigger the error summary). Each error is text under the field (`aria-describedby`, `aria-invalid="true"`) with an icon, not just a red border. |
| 4 | **P0** | Card fields lack `inputmode` and `autocomplete` | Users type a 16-digit number on a phone keyboard without a number pad, and password managers / Apple Pay / Google autofill cannot fill the form. This is one of the biggest conversion levers on mobile checkout. | `autocomplete="cc-number" inputmode="numeric"`, `autocomplete="cc-exp" inputmode="numeric"` (format MM / YY automatically), `autocomplete="cc-csc" inputmode="numeric"`, `autocomplete="cc-name"`, `autocomplete="postal-code"`, `autocomplete="email"`. Separate `name` attributes per field so autofill works. |
| 5 | **P1** | Labels are 12px `#A1A1AA` on white | `#A1A1AA` on white is **2.6:1**, far below the 4.5:1 AA minimum, and 12px is the smallest text on the page. Labels are the one thing a user must read to fill the field correctly. | `text-sm` (14px) or `text-base` (16px) minimum, colour zinc-700 (`#3F3F46`, 10.4:1) or zinc-900. Place labels above the input, not just placeholders — placeholders disappear on typing. Keep `aria-describedby` for helper text. |
| 6 | **P1** | Success toast top-right, 2-second auto-dismiss | A checkout success is the most important message in the flow. Top-right is far from the thumb on mobile, 2 seconds is too short to read for many users, and auto-dismissing status messages violates WCAG 2.2.1 (Timing Adjustable) unless it can be paused. Screen-reader users can miss a transient toast entirely. | Replace the toast with a **dedicated confirmation page or full-screen success state**: order number, email we sent the receipt to, amount, delivery estimate, and a "View order" link. If a toast is kept for partial failures, give it `role="status"` + a 6–8s minimum or persistent dismiss button, and anchor it bottom-centre above the safe area. Move focus to the success heading on arrival. |
| 7 | **P1** | No cancellation policy or total breakdown before paying | Users bail to compare, or pay and dispute later. Legal exposure in many jurisdictions (EU consumer rights, distance selling) requires pre-contract information. | Collapsible order summary above the Pay button: items, subtotal, shipping, tax, total. One line under the button: "You can cancel within 24 hours — see policy" linking to the policy page (opens in a new tab? Better a sheet so the form state is preserved). |
| 8 | **P2** | Button spinner without label or lockout | A spinner alone is ambiguous to screen readers, and double-taps can fire a second payment request. | Disable the button during the request, swap text to "Processing payment…" with `aria-busy="true"` and a polite live region announcement; restore on error. Keep the spinner `aria-hidden`. |
| 9 | **P2** | Red-only errors / no error summary | Related to 3 and colour-only. | Add an error summary at the top of the form after submit (`role="alert"`, list of links to each field) and icon + text for inline errors. |
| 10 | **P2** | CVC / expiry are plain inputs | Same root cause as 4. | Numeric keyboards, `maxlength`, auto-slash for MM/YY, `inputmode="numeric"`, and show a small card illustration hint where CVC lives. |

## Suggested order of work

1. **Today (P0):** single-column form below `sm`, show the total in the sticky Pay button and an order summary line, add `inputmode`/`autocomplete` on card fields, add blur validation with text errors and focus-first-error on submit.
2. **This sprint (P1):** fix label colour/size, replace the toast with a real success page, add the order summary breakdown and cancellation policy link, announce processing state properly.
3. **Polish (P2):** error summary, expiry formatting, visual CVC hint, double-submit guard.

## Accessibility notes for the rebuild

- Wrap each field in a `<div>` with a single `<label for>`; errors are `<p id="err-card" class="text-sm text-red-700">` referenced by `aria-describedby`, and the input carries `aria-invalid="true"` only while the error is current.
- The sticky footer should use `padding-bottom: max(1rem, env(safe-area-inset-bottom))` so the Pay button is not covered by iOS home indicator, and it should not cover the last field — reserve space with `scroll-padding-bottom` or a spacer.
- Card number grouping ("4242 4242 4242 4242") and brand icon are handled by the payment processor (Stripe Elements, Adyen Drop-in). Using their hosted fields would remove findings 4, 7 and 10 from your code entirely and shift PCI scope — strongly consider it rather than hand-building card inputs.
- Test with VoiceOver (iOS) and TalkBack (Android) on a real 360px device, and with a 200% zoom / large text setting.

The single highest-leverage change is #1: on a 360px phone the 3-column layout makes the form unusable before any other issue matters.""",
        },
    ],
    "reasoning": (
        "Effort: high\n\n"
        "This is a multi-issue critique of a checkout spec, so a short answer would be dishonest — several of these issues lose real money, "
        "and the user asked for severity and fixes. Let me work through the spec item by item, rank by impact on conversion and accessibility, and "
        "group related fixes so the answer is actionable rather than a flat list.\n\n"
        "1. 3 columns at 360px: on a 360px viewport, minus 16px padding each side and two gaps, each column is roughly 90–100px. Card numbers, "
        "emails, addresses will truncate, overflow or force horizontal scroll; on-screen keyboards cover half the screen. This is a P0 — the form "
        "is effectively broken on the most common checkout device. Fix: single column below sm (640px), 3-col only at md+ for genuinely grouped "
        "fields; expiry + CVC can share one row at two columns max. 44px targets, 16px input font to stop iOS zoom.\n\n"
        "2. Pay button without total: asking for money without showing the amount is both a trust problem and a dark-pattern smell; it's a top "
        "cart-abandonment reason. P0. Fix: Pay $84.20 on the button, plus a one-line order summary above it (subtotal, shipping, tax) and a "
        "tappable breakdown.\n\n"
        "3. Validation only on submit, red-only: the user presses the most consequential button to discover basic format errors. On mobile the "
        "first invalid field may be off-screen. Red-only also fails WCAG 1.4.1. P0. Fix: validate on blur for format, clear on input, on submit "
        "scroll and focus first invalid field, error text under the field with aria-describedby and aria-invalid, icon plus text. Do not disable "
        "submit based on validation state — users need to press it to see errors; only disable while the request is in flight.\n\n"
        "4. Card inputs missing inputmode and autocomplete: direct conversion hit — no numeric keypad, no Apple Pay / Google / password-manager "
        "autofill. P0 and almost free to fix: cc-number, cc-exp, cc-csc, cc-name, email, postal-code with inputmode numeric for the card fields, "
        "distinct name attributes. Also note that using Stripe Elements or a similar hosted field removes most of this from scope and reduces PCI "
        "burden; worth recommending as the real long-term answer.\n\n"
        "5. Labels 12px #A1A1AA on white: that's about 2.6:1 contrast, fails 4.5:1 badly, and it's the smallest text on the page; labels are "
        "load-bearing. P1. Fix: 14–16px, zinc-700 (about 10.4:1) or zinc-900, label above input, placeholders not used as labels.\n\n"
        "6. Toast top-right, 2s auto-dismiss for success: checkout success is the most important message; top-right is out of thumb reach, 2s is "
        "short, auto-dismissing status violates WCAG 2.2.1 and screen readers can miss it. P1. Fix: dedicated confirmation page or full-screen "
        "success state with order number, email, amount, delivery estimate, view-order link, and focus moved to the heading. If toasts remain for "
        "errors, bottom-centre, role=status, persistent or 6–8s with dismiss.\n\n"
        "7. No total breakdown or cancellation policy before paying: hurt conversion (users leave to compare) and legal exposure in many "
        "jurisdictions (pre-contract info requirements). P1. Fix: collapsible order summary (items, subtotal, shipping, tax, total) and a "
        "cancellation line linking to the policy; a sheet or new tab preserves form state.\n\n"
        "8. Spinner only, 2s: ambiguous to screen readers, double-submit risk. P2: disable during request, swap label to Processing payment…, "
        "aria-busy, polite live region, spinner aria-hidden, restore on error.\n"
        "9. No error summary: add role=alert summary at top with links to fields. P2.\n"
        "10. CVC/expiry plain inputs: same family as 4; numeric keyboard, maxlength, auto-slash MM/YY. P2.\n\n"
        "Structure: a short verdict, a severity table with why-it-matters and fix columns so it can be pasted into a ticket, then an ordered work "
        "plan (P0 today, P1 sprint, P2 polish), then a11y notes. Calling out hosted payment fields as the strategic alternative is worth including "
        "because it eliminates whole classes of these bugs and PCI scope. Prioritisation rationale: 1–4 are P0 because they either break on the "
        "primary device or directly cause failed payments; 5–7 are P1 because they damage trust, conversion, or legal compliance without breaking "
        "the flow outright; 8–10 are real but lower impact polish. Keep the table scannable and avoid repeating the same fix three times — group "
        "5/9 under colour+text errors and 4/10 under card input ergonomics.\n\n"
        "Finally note sticky footer safe-area padding and scroll-padding so the button doesn't cover the last field or sit under the iOS home "
        "indicator. Highest-leverage single change is the 3-column grid."
    ),
    "meta": {"source": "synthetic:seed-v1-handwritten", "license": "Apache-2.0", "split": "train", "tags": ["checkout", "critique", "forms", "auto"]},
})
