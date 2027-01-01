---
name: observatory-motion-craft
description: >-
  Guides JyotishVeda's Framer Motion spring choreography, shared-element nav
  pills, pointer-tracked Liquid Glass refraction sheen, dual-audience Planet
  Inspector Drawer, ErrorBoundary resilience, and JSON backup/consultation
  export patterns. Use when enhancing interactivity, animations, or
  enterprise polish across the frontend.
---

# Observatory Motion & Enterprise Polish Craft

## Motion Choreography (Framer Motion)

1. **Always wrap the root app** in `<MotionConfig reducedMotion="user">` so OS accessibility settings cleanly disable non-essential motion.
2. **One cohesive physics curve:** Prefer `{ type: "spring", stiffness: 360, damping: 32 }` (or CSS `--spring: cubic-bezier(0.22, 1, 0.36, 1)`) for shared-element transitions (`layoutId="activeNavPill"`, `layoutId="depthPill"`), drawers, and tab switches (`AnimatePresence mode="wait"`).
3. **Motion answers intent:** Use subtle entrance choreography for tab transitions and interactive feedback (hover sheen, drawer slide, pill glide) — avoid distracting looping bounces on every card.
4. **Animate compositor properties only:** Stick to `transform` and `opacity`; never animate `width`/`height`/`top`/`left` on high-frequency frames.

## Dual-Audience Inspector & Enterprise Standards

1. **Unified Planet Inspector (`PlanetInspectorDrawer.tsx`):** Clicking any planet (in D1, D9, Navagraha table, Shadbala, or Cosmic Orrery) opens the slide-out drawer with a **`Plain English View` | `Master Astrologer Data`** toggle (exposing DE441 coordinates, speed, declination, D1/D2/D9/D10/D60 deity, 6-fold Shadbala breakdown, Vimshopaka, KP Star/Sub/SS lord, and Graha Drishti).
2. **Resilience:** Wrap `<App />` in `ErrorBoundary.tsx` so runtime errors show a calm recovery card instead of a white screen.
3. **Action Feedback:** Confirm saves, exports, copies, and event pins through `ToastStack` (`aria-live="polite"`).
4. **Consultation Utilities:** Support JSON export/import of saved charts and one-click copy of a verified astronomical summary (`DE441`, `JD`, `LST`, `Ayanamsa`, `SAV 337/337`).
