## Step 1 — New design system: variables.css
- Replaced `frontend/src/styles/variables.css` with a refined dark-slate palette
- New fonts: `Rajdhani` (display/headings), `DM Sans` (body), `JetBrains Mono` (data)
- Darker background scale: `#070a0d` → `#0d1117` → `#161c22`
- Warm off-white text (`#e6e0d8`) instead of stark white
- Angular border-radius scale: 2/3/4px (was 4/8/12px)
- Added `--glow-red`, `--color-primary-glow`, `--color-accent` (amber), `--color-border-bright`
- Why: Inter/generic palette was indistinguishable from thousands of AI-generated dashboards

## Step 2 — Google Fonts preload
- Updated `frontend/index.html` to preload Rajdhani, DM Sans, and JetBrains Mono from Google Fonts
- Why: Font imports belong in <head> for performance; CSS @import blocks rendering

## Step 3 — Global body texture and reset
- Rewrote `frontend/src/index.css`
- Body now has a dot-grid background texture (radial-gradient 26px × 26px) fixed to viewport
- Provides visual depth; cards and surfaces sit above the texture
- DM Sans replaces Inter as body font
- Added `::selection` with F1 red background
- Why: Dot-grid is a subtle but distinctive pattern that ties the whole app together

## Step 4 — Global card, form, and layout styles
- Rewrote `frontend/src/App.css`
- Cards: darker surface, left-edge red gradient shimmer on hover (`::before` pseudo)
- Page titles: Rajdhani uppercase with tracked letters and a 28px red underline bar
- Form inputs: bottom-border-only style (no full box border) — refined, intentional
- Labels: uppercase, tracked, 10px Rajdhani — reads like a telemetry instrument label
- Select arrows: custom SVG chevron matching the muted text color
- Why: Bottom-border-only inputs are a key differentiator from generic card-form layouts

## Step 5 — Home page hero redesign
- Rewrote `frontend/src/pages/Home.jsx`
- Two-column layout: hero text left, feature cards right
- "STRATEGY" / "SIMULATOR" stacked in giant Rajdhani (up to 100px, fluid clamp)
- "STRATEGY" in text color, "SIMULATOR" in F1 red — typographic split
- Red separator line with dot accent
- Meta stats row showing 24 Circuits / 2021-2024 Seasons / XGBoost
- Feature cards: numbered 01–04, left-border-accent on hover, slide-in animation
- Rewrote `frontend/src/pages/Home.module.css` with staggered card entrance animation

## Step 6 — Header redesign
- Updated `frontend/src/components/Layout/Header.jsx`
  - Replaced ☰ text with proper CSS bar elements
  - Logo changed to "F1 / SIM" with styled separator
  - Nav uses NavLink with isActive for dynamic underline
- Rewrote `frontend/src/components/Layout/Header.module.css`
  - Header has red-tinted bottom shadow for brand accent
  - Logo: "F1" in red Rajdhani, "/" in dim grey, "SIM" in sub-color
  - Nav links: Rajdhani uppercase with animated underline that grows on hover
  - Active link shows full underline

## Step 7 — Sidebar redesign
- Updated `frontend/src/components/Layout/Sidebar.jsx`
  - Replaced emoji icons with 2-letter abbreviation badges (DB, LT, SS, RK, TM)
  - Added "NAVIGATION" section header
- Rewrote `frontend/src/components/Layout/Sidebar.module.css`
  - Added vertical red gradient track line at left edge
  - Links: Rajdhani labels, mono abbr badges
  - Active: red-tinted background with left border accent

## Step 8 — Button redesign
- Rewrote `frontend/src/components/Common/Button.module.css`
- Rajdhani uppercase, tracked letters
- Primary: red fill with red glow on hover
- Secondary/ghost: dark surface with border
- Added active state (translateY 1px press effect)

## Step 9 — Dashboard stat cards upgrade
- Rewrote `frontend/src/pages/Dashboard.jsx`
- Stat numbers in 42px Rajdhani bold in red
- Added command hints to System Status items (shows which script to run)
- Quick Start section redesigned with step numbers in mono red

## Step 10 — Footer update
- Updated `frontend/src/components/Layout/Footer.module.css`
- Dark background, very subtle text, thin separator line
