# ToolVerse Universal Design System Specification (`DESIGN.md`)

> **Master Design System, Component Blueprint & Layout Architecture**  
> Version: `3.2.0-Universal`  
> Architecture: **Tier A** (Core Platform), **Tier B** (13 Category Hubs), **Tier C** (64+ Tool Workspaces)  
> Aesthetic: **Modern Interactive Light Glassmorphism with Dual Cyber Dark Companion**

---

## 1. System Architecture & Core Aesthetic Pillars

The ToolVerse Design System is engineered for ultra-fast, client-side SaaS utilities. It combines lightweight glassmorphic depth with distraction-free usability and perfect optical vertical rhythm.

```mermaid
graph TD
    A[ToolVerse Design System] --> B[Theme Engine]
    A --> C[Typography Scale]
    A --> D[Layout & Grid System]
    A --> E[5-Block Tool Architecture]
    A --> F[5 Tool Page Archetypes]

    B --> B1[Light Theme #F8FAFC Base]
    B --> B2[Dark Theme #090C15 Base]
    B --> B3[Admin Studio Cyber Dark]

    D --> D1[Max-W-7xl 1280px Container]
    D --> D2[1:1 Balanced Vertical Rhythm]
    D --> D3[12-Column Responsive Grid]

    E --> E1[Block 1: Global Nav]
    E --> E2[Block 2: Standardized Hero]
    E --> E3[Block 3: Workspace Canvas]
    E --> E4[Block 4: SEO & Guide Section]
    E --> E5[Block 5: Carousel & Footer]
```

### 1.1 Aesthetic Pillars
- **Atmospheric Ambient Mists:** Fixed multi-layer pastel radial gradients that provide soft atmospheric depth without visual clutter or contrast degradation.
- **Translucent Glass Cards:** High-spec glassmorphism using `backdrop-filter: blur(16px-20px)` and subtle border highlights (`rgba(226, 232, 240, 0.85)` / `rgba(255, 255, 255, 0.09)`).
- **1:1 Optical Balance:** Strict vertical rhythm maintaining generous top breathing room (`64px–80px` below navbar) and symmetrical spacing to the workspace canvas (`40px–48px`).
- **Seamless Dual-Theme State:** Instant zero-flicker toggle between Light and Dark themes with `localStorage` persistence and 100% selector consistency.
- **AAA Accessibility Contrast:** Crisp slate typography on light backgrounds (`#0F172A` / `#1E293B`) and high-contrast glowing text on dark surfaces (`#F8FAFC` / `#CBD5E1`).

---

## 2. Complete Color Tokens & Palettes

### 2.1 Light Theme (Default Public & Tool Theme)

| Token | CSS Variable | Value / Hex / RGBA | Usage & Scope |
| :--- | :--- | :--- | :--- |
| **Base Foundation** | `--bg-main` | `#F8FAFC` | Main canvas background (Slate 50 Ice) |
| **Top-Left Mist** | `--bg-gradient-1` | `rgba(238, 242, 255, 0.80)` | 20% 10% radial glow (Indigo 50 tint) |
| **Top-Right Mist** | `--bg-gradient-2` | `rgba(243, 232, 255, 0.70)` | 80% 25% radial glow (Purple 50 tint) |
| **Bottom Glow** | `--bg-gradient-3` | `rgba(224, 231, 255, 0.50)` | 50% 80% subtle bottom radial glow |
| **Glass Card Canvas** | `--glass-bg` | `rgba(255, 255, 255, 0.90)` | Translucent white card surface |
| **Glass Border** | `--glass-border` | `rgba(226, 232, 240, 0.85)` | Clean card outline (Slate 200) |
| **Primary Brand Accent**| `--accent-indigo` | `#4F46E5` | Electric Indigo brand highlight |
| **Secondary Accent** | `--accent-violet` | `#7C3AED` | Royal Violet gradient partner |
| **Brand Gradient** | `--accent-gradient`| `linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%)` | Primary CTA buttons & active states |
| **Primary Heading Text**| `--text-primary` | `#0F172A` | Hero titles, headings, strong emphasis |
| **Body Content Text** | `--text-body` | `#1E293B` / `#334155` | Paragraphs, labels, descriptions |
| **Muted Meta Text** | `--text-muted` | `#64748B` | Subtitles, footnotes, counters |
| **Form Input Surface** | `--input-bg` | `#FFFFFF` | Input fields, textareas, dropdowns |
| **Input Border** | `--input-border` | `#E2E8F0` | Default idle border for input fields |
| **Focus Ring Accent** | `--focus-ring` | `rgba(99, 102, 241, 0.25)` | 4px glow on form input focus |

### 2.3 Admin Studio Dual-Theme System
- **Dark Theme (Default):** Base `#090C15`, cyber glass panels `rgba(15, 20, 35, 0.75)`, dark sidebar, glowing indigo/purple accents.
- **Light Theme Companion (`html.light`):** Base `#F8FAFC`, translucent pure white panels `rgba(255, 255, 255, 0.94)`, clean slate borders `#E2E8F0`, `#0F172A` high-contrast text, active indigo highlights `#4F46E5`.
- **Admin Switcher Button:** Topbar `#adminThemeToggleBtn` toggles `tv_admin_theme` with instant persistence and anti-flicker `<head>` loader.

---

## 3. Typography & Font Scale Hierarchy

```html
<!-- Google Fonts Universal Optimization Tag -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
```

### 3.1 Font Family Roles
1. **`'Outfit'` (Display, Branding & Headings):** Geometric, modern, impactful. Used for Tool Titles (`<h1>`), Category Names, Hero Banners, and the ToolVerse brand mark.
2. **`'Inter'` (User Interface & Body Text):** Clean, crisp, neutral. Used for breadcrumbs, button text, labels, input fields, paragraphs, and tables.
3. **`'JetBrains Mono'` (Code & Data Metrics):** Developer-grade monospace. Used for code editors, JSON outputs, file sizes, hashes, and calculator score readouts.
4. **`'Material Symbols Outlined'` & `'Lucide Icons'`:** Universal iconography set.

### 3.2 Typography Scale & Weights

| Style Role | Font Family | Size (Desktop / Mobile) | Weight | Line-Height | Tracking |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Master Hero H1** | Outfit | `3rem` (48px) / `2.25rem` (36px) | 900 (Black) | `1.15` | `-0.03em` |
| **Tool Title H1** | Outfit | `3rem` (48px) / `2rem` (32px) | 900 (Black) | `1.15` | `-0.025em`|
| **Section Header H2**| Outfit | `1.75rem` (28px) / `1.5rem` (24px) | 800 (ExtraBold) | `1.25` | `-0.02em` |
| **Card Header H3** | Outfit / Inter | `1.125rem` (18px) / `1rem` (16px) | 700 (Bold) | `1.35` | `-0.01em` |
| **Hero Subtitle** | Inter | `1.125rem` (18px) / `1rem` (16px) | 400 (Regular) | `1.6` | `normal` |
| **Standard Body** | Inter | `0.9375rem` (15px) | 400 (Regular) | `1.6` | `normal` |
| **Form Labels** | Inter | `0.875rem` (14px) | 600 (SemiBold) | `1.4` | `0.01em` |
| **Badges / Buttons** | Outfit / Inter | `0.875rem` (14px) | 700 (Bold) | `1.0` | `0.02em` |
| **Monospace / Code** | JetBrains Mono | `0.8125rem` (13px) | 500 (Medium) | `1.5` | `normal` |

---

## 4. Layout Architecture, Grids & Vertical Rhythm

### 4.1 Master Container & Viewport System
- **Global Max-Width:** `max-w-7xl` (`1280px`) with fluid horizontal padding (`px-4 sm:px-6 lg:px-8`).
- **Hero Header Max-Width:** `max-w-4xl` (`896px`) centered (`mx-auto`).
- **Single-Column Tool Workspace Max-Width:** `max-w-4xl` to `max-w-5xl` (`896px–1024px`).
- **Split 2-Column Tool Workspace Max-Width:** `max-w-7xl` (`1280px`).

### 4.2 1:1 Optical Vertical Rhythm (Standardized Spacing)
To prevent tools from appearing cramped at the top or disconnected from their action areas:
- **Navbar Height:** Fixed `64px` (`#mainNavbar { height: 64px; }`).
- **Top Canvas Padding:** `pt-24 sm:pt-28` (`96px–112px`).
  - *Resulting Breathing Space:* **`32px–48px`** clean distance between bottom of navbar and breadcrumb pill.
- **Hero-to-Workspace Gap:** `space-y-6 sm:space-y-8` (`24px–32px`).
- **Section-to-Section Gap:** `space-y-12 sm:space-y-16` (`48px–64px`).
- **Footer Top Margin:** `mt-auto pt-16`.

```
+-------------------------------------------------------------------+
| GLOBAL NAVBAR (Fixed 64px)                                       |
+-------------------------------------------------------------------+
|                        64px–80px Top Breathing Room               |
|                                                                   |
|   [ 🏠 Home / Category / Tool Name (Floating Glass Pill) ]        |
|                                                                   |
|        [ 🛠️ 72px Icon ]   Tool Title (48px Bold H1)               |
|                                                                   |
|             Subtitle (18px Clean Balanced Text)                   |
|                                                                   |
|                        40px–48px Symmetrical Gap                  |
+-------------------------------------------------------------------+
| INTERACTIVE TOOL WORKSPACE CANVAS (Block 3)                       |
| [ Input Component Area ]   -->   [ Primary Action CTA & Output ]  |
+-------------------------------------------------------------------+
```

---

## 5. Tool Page Types & Length Archetypes

All 64+ tools are categorized into **5 standardized Page Archetypes** ensuring consistent visual proportions, layout density, and page length:

```
┌──────────────────────────────┬───────────────────────────────┬───────────────────────────────┐
│ Archetype                    │ Page Length                   │ Grid Layout                   │
├──────────────────────────────┼───────────────────────────────┼───────────────────────────────┤
│ 1. Compact Single-Input      │ Short (800px–1100px)          │ Centered 1-Column (max-w-4xl) │
│ 2. Split 2-Column Workspace  │ Medium (1100px–1500px)        │ 2-Column Equal Grid (1fr 1fr) │
│ 3. Media & File Dropzone     │ Medium-Long (1200px–1600px)   │ Stacked 1-Column + Drop Canvas│
│ 4. Data-Dense Table & Report │ Long (1500px–2200px)          │ Full 12-Column Dashboard Grid │
│ 5. Multi-Field Configurator  │ Standard (1000px–1400px)      │ 2-Column Form + Live Preview  │
└──────────────────────────────┴───────────────────────────────┴───────────────────────────────┘
```

### 5.1 Archetype 1: Compact Single-Input Utility (Short Length)
- **Use Cases:** Domain Hosting Checker, WHOIS Lookup, Server Status Checker, Age Calculator, IP Lookup, Word Counter.
- **Layout:** Centered single-column card (`max-w-3xl` / `max-w-4xl`).
- **Structure:**
  - Input field with embedded action button or right-aligned primary CTA button.
  - Instant compact result summary card below with key value pairs and copy triggers.
- **Page Height:** `~800px – 1100px`.

### 5.2 Archetype 2: Split 2-Column Interactive Workspace (Medium Length)
- **Use Cases:** HTML Viewer, JSON Formatter & Validator, Markdown Live Preview, Meta Tag Analyzer, CSS Minifier.
- **Layout:** Responsive 2-column grid (`grid grid-cols-1 lg:grid-cols-2 gap-6 max-w-7xl`).
- **Structure:**
  - **Left Column:** Code editor textarea, sample load buttons, clear button, line counters.
  - **Right Column:** Live rendered HTML/Tree-view DOM output, minified code viewer, copy and download buttons.
- **Page Height:** `~1100px – 1500px`.

### 5.3 Archetype 3: Media & File Dropzone Canvas (Medium-Long Length)
- **Use Cases:** Compress Image To 10Kb, PDF to Word, Image Resizer, Background Remover, Instagram Video Downloader.
- **Layout:** Full-width interactive dropzone canvas (`max-w-5xl`).
- **Structure:**
  - Large dashed drag & drop file upload zone with file type validation and size pill.
  - Interactive parameter sliders (Compression Quality %, Dimensions WxH, Format Dropdown).
  - Processing progress bar and side-by-side Before/After preview comparisons with Download ZIP/File button.
- **Page Height:** `~1200px – 1600px`.

### 5.4 Archetype 4: Data-Dense Table & Report Hub (Long Length)
- **Use Cases:** Keyword Rank Tracker, Backlink Checker, Domain Authority Checker, Broken Links Finder.
- **Layout:** Multi-metric summary header + full-width data table (`max-w-7xl`).
- **Structure:**
  - 3 to 4 Stat Callout cards (Total Backlinks, Dofollow %, Domain Rating, Spam Score).
  - Searchable, sortable, paginated data table with export CSV/JSON actions.
- **Page Height:** `~1500px – 2200px`.

### 5.5 Archetype 5: Multi-Field Configurator / Generator (Standard Length)
- **Use Cases:** Password Generator, QR Code Generator, Robots.txt Generator, XML Sitemap Generator.
- **Layout:** 2-Column Asymmetric Grid (`lg:grid-cols-12`: 7 cols Form Controls, 5 cols Live Output).
- **Structure:**
  - Form toggles, sliders, radio selectors, and custom parameters.
  - Sticky live card preview updating in real-time with 1-click clipboard copy.
- **Page Height:** `~1000px – 1400px`.

---

## 6. Tier C 5-Block Universal Component Blueprints

Every tool workspace screen adheres strictly to the **5-Block Component Architecture**:

```
+-------------------------------------------------------------------------------------------------------+
| BLOCK 1: GLOBAL NAVIGATION HEADER (Fixed 64px, Tool Shopee Logo, Categories, Links, Theme, Auth CTA)  |
+-------------------------------------------------------------------------------------------------------+
| BLOCK 2: TOOL HERO HEADER (Pill Breadcrumbs, 72px Icon, 48px Bold Title, Subtitle)|
+-----------------------------------------------------------------------------------+
| BLOCK 3: INTERACTIVE TOOL WORKSPACE CANVAS (Input Panel, Action CTA, Output Panel)|
+-----------------------------------------------------------------------------------+
| BLOCK 4: EDUCATIONAL CONTENT & SEO SECTION (3-Step Guide, 4 Features, 4 FAQs)     |
+-----------------------------------------------------------------------------------+
| BLOCK 5: RELATED TOOLS CAROUSEL & UNIVERSAL MASTER FOOTER                         |
+-----------------------------------------------------------------------------------+
```

### 6.1 Block 2: Standardized Hero Header Code Snippet
```html
<header class="text-center max-w-4xl mx-auto flex flex-col items-center space-y-4 mb-2">
    <!-- Floating Glass Breadcrumb Pill with Live Status Indicator -->
    <nav class="inline-flex items-center gap-2 bg-white/85 dark:bg-slate-900/70 backdrop-blur-md border border-slate-200/80 dark:border-slate-800 shadow-2xs px-4 py-1.5 rounded-full text-xs font-semibold text-slate-500 flex-wrap justify-center">
        <a href="/" class="hover:text-indigo-600 transition-colors flex items-center gap-1">
            <span class="material-symbols-outlined text-sm">home</span>
            <span>Home</span>
        </a>
        <span class="text-slate-300 dark:text-slate-700">/</span>
        <a href="/all-tools?category={{ current_tool.category }}" class="hover:text-indigo-600 transition-colors">{{ current_tool.category or 'Tools' }}</a>
        <span class="text-slate-300 dark:text-slate-700">/</span>
        <span class="text-indigo-600 dark:text-indigo-400 font-bold flex items-center gap-1.5">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
            {{ current_tool.name }}
        </span>
    </nav>

    <!-- Large Interactive Tool Icon & Luxury Title -->
    <div class="flex flex-col sm:flex-row items-center justify-center gap-3.5 mt-1 group">
        <div class="w-16 h-16 sm:w-18 sm:h-18 rounded-2xl sm:rounded-3xl bg-gradient-to-tr from-indigo-600 via-indigo-700 to-purple-600 text-white flex items-center justify-center shadow-xl shadow-indigo-500/25 ring-4 ring-indigo-50/80 dark:ring-indigo-950/40 group-hover:scale-105 group-hover:shadow-indigo-500/40 transition-all duration-300 flex-shrink-0 cursor-default">
            <span class="material-symbols-outlined text-3xl sm:text-4xl font-bold transition-transform duration-300 group-hover:rotate-6">{{ current_tool.icon or 'build' }}</span>
        </div>
        <h1 class="font-['Outfit'] text-3xl sm:text-4xl md:text-5xl font-black text-slate-900 dark:text-white tracking-tight text-center leading-tight">
            {{ current_tool.name }}
        </h1>
    </div>

    <!-- Large Clean Subtitle -->
    <p class="text-slate-600 dark:text-slate-400 text-base sm:text-lg leading-relaxed max-w-2xl text-center font-normal">
        {{ current_tool.description or 'Fast, private, and interactive on-device utility tool.' }}
    </p>
</header>
```

### 6.2 Block 3: Primary Interactive Workspace Canvas Code Snippet
```html
<section class="w-full max-w-7xl mx-auto">
    <div class="glass-card p-6 sm:p-8 rounded-3xl border border-slate-200/80 dark:border-slate-800 bg-white/90 dark:bg-slate-900/80 backdrop-blur-xl shadow-xl shadow-indigo-500/5">
        <!-- Embedded Dynamic Tool Workspace Content -->
        {{ dynamic_workspace | safe }}
    </div>
</section>
```

---

## 7. 13-Category Component Lookup Matrix

| Category ID | Category Name | Tool Count | Primary Archetype | Input Component Type | Output Component Type |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **01** | **Text Analysis Tools** | 7 | Archetype 2 (Split) | Rich Textarea with Live Counter | Highlighted Score Canvas + Copy |
| **02** | **Design Studio** | 4 | Archetype 3 (Media) | Interactive Vector Canvas | SVG/PNG Export Frame |
| **03** | **Image Editing Tools** | 6 | Archetype 3 (Media) | Multi-File Image Dropzone | Before/After Slider + ZIP Download |
| **04** | **Keywords Tools** | 5 | Archetype 4 (Table) | Keyword / Domain Input Box | SERP Rank Data Table + CSV Export |
| **05** | **Backlink Tools** | 4 | Archetype 4 (Table) | Domain URL Deep-Search Bar | Dofollow/Nofollow Donut + List |
| **06** | **Website Mgmt Tools** | 10 | Archetype 2 (Split) | URL Search Bar / Code Editor | Performance Gauge + Code Viewer |
| **07** | **Website Tracking** | 4 | Archetype 1 (Compact) | Domain/IP Address Input | Server 200 OK Card + Geo Map |
| **08** | **Domains Tools** | 4 | Archetype 1 (Compact) | Single / Bulk Domain Box | DA/PA Meter + Expiration Timeline |
| **09** | **Meta Tags Tools** | 3 | Archetype 5 (Config) | Multi-Field OpenGraph Form | Social Card Preview + HTML Box |
| **10** | **Online PDF Tools** | 5 | Archetype 3 (Media) | PDF Thumbnail Reordering Grid | Download Converted Document |
| **11** | **Development Tools** | 5 | Archetype 2 (Split) | Monospace Code Textarea | Minified / Tree-View Output |
| **12** | **Online Calculators** | 4 | Archetype 1 (Compact) | Datepicker / Numeric Input Grid| Big Metric Callout Cards |
| **13** | **Utilities Tools** | 3 | Archetype 5 (Config) | Parametric Config Selectors | Formatted List + Clipboard Copy |

---

## 8. Complete Master CSS Code Specification

This complete CSS block enforces the exact light and dark theme companion across all platform files:

```css
/* ==========================================================================
   TOOLVERSE UNIVERSAL DUAL-THEME STYLING SYSTEM (design.md)
   ========================================================================== */

/* 1. Global Tokens */
:root {
    --bg-main: #F8FAFC;
    --bg-gradient-1: #EEF2FF;
    --bg-gradient-2: #F3E8FF;
    --accent-indigo: #4F46E5;
    --accent-violet: #7C3AED;
}

/* 2. Light Theme Foundation (Untouched Pure Slate Ice) */
body,
body.light-mesh-gradient,
.light-mesh-gradient {
    background-color: #F8FAFC !important;
    background-image: none !important;
    color: #1E293B !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.ambient-bg {
    position: fixed !important;
    inset: 0 !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    pointer-events: none !important;
    z-index: -1 !important;
    background: 
        radial-gradient(circle at 20% 10%, rgba(238, 242, 255, 0.8) 0%, transparent 40%),
        radial-gradient(circle at 80% 25%, rgba(243, 232, 255, 0.7) 0%, transparent 45%),
        radial-gradient(circle at 50% 80%, rgba(224, 231, 255, 0.5) 0%, transparent 50%) !important;
    background-color: #F8FAFC !important;
}

/* 3. Universal Glass Cards & Surfaces */
.glass-card,
.workspace-canvas,
.card-wrapper {
    background: rgba(255, 255, 255, 0.90) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(226, 232, 240, 0.85) !important;
    border-radius: 24px !important;
    box-shadow: 0 10px 30px -5px rgba(79, 70, 229, 0.05), 0 4px 12px -2px rgba(0, 0, 0, 0.02) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

.glass-card:hover {
    box-shadow: 0 20px 40px -10px rgba(99, 102, 241, 0.14) !important;
    border-color: rgba(99, 102, 241, 0.35) !important;
}

/* 4. Primary CTA Gradient Buttons */
.btn-primary-cta,
.btn-gradient {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%) !important;
    color: #FFFFFF !important;
    font-family: 'Outfit', 'Inter', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    padding: 0.85rem 2.2rem !important;
    border-radius: 16px !important;
    border: none !important;
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.35) !important;
    cursor: pointer !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    gap: 0.5rem !important;
}

.btn-primary-cta:hover,
.btn-gradient:hover {
    transform: translateY(-2px) scale(1.01) !important;
    box-shadow: 0 10px 28px rgba(79, 70, 229, 0.48) !important;
}

/* 5. Inputs & Textareas */
.form-input-glass,
.url-input-field,
.date-picker-input {
    width: 100% !important;
    background: #FFFFFF !important;
    border: 1.5px solid #E2E8F0 !important;
    border-radius: 16px !important;
    padding: 0.85rem 1.25rem !important;
    font-size: 0.95rem !important;
    color: #0F172A !important;
    transition: all 0.2s ease !important;
}

.form-input-glass:focus,
.url-input-field:focus {
    border-color: #4F46E5 !important;
    box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.15) !important;
    outline: none !important;
}

/* ==========================================================================
   6. UNIVERSAL DARK THEME COMPANION ENFORCER (<html class="dark">)
   ========================================================================== */
html.dark,
html.dark body,
html.dark body.light-mesh-gradient,
html.dark .light-mesh-gradient {
    background-color: #090C15 !important;
    color: #F1F5F9 !important;
    background-image: none !important;
}

html.dark .ambient-bg {
    position: fixed !important;
    inset: 0 !important;
    top: 0 !important;
    left: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    pointer-events: none !important;
    z-index: -1 !important;
    background: 
        radial-gradient(circle at 20% 10%, rgba(99, 102, 241, 0.18) 0%, transparent 45%),
        radial-gradient(circle at 80% 25%, rgba(168, 85, 247, 0.15) 0%, transparent 50%),
        radial-gradient(circle at 50% 80%, rgba(59, 130, 246, 0.08) 0%, transparent 50%) !important;
    background-color: #090C15 !important;
}

html.dark .glass-card,
html.dark .workspace-canvas,
html.dark .card-wrapper,
html.dark .canvas-card,
html.dark .calculator-card,
html.dark .tool-card {
    background: rgba(19, 26, 46, 0.78) !important;
    border-color: rgba(255, 255, 255, 0.09) !important;
    box-shadow: 0 10px 30px -5px rgba(0, 0, 0, 0.5) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    color: #F1F5F9 !important;
}

html.dark .form-input-glass,
html.dark .url-input-field,
html.dark input[type="text"],
html.dark input[type="number"],
html.dark input[type="url"],
html.dark textarea,
html.dark select {
    background-color: rgba(15, 23, 42, 0.85) !important;
    border-color: rgba(255, 255, 255, 0.12) !important;
    color: #F8FAFC !important;
}

html.dark .output-panel,
html.dark .result-card,
html.dark .output-canvas,
html.dark pre,
html.dark code {
    background-color: rgba(10, 15, 29, 0.90) !important;
    border-color: rgba(255, 255, 255, 0.10) !important;
    color: #E2E8F0 !important;
}

html.dark .text-slate-900,
html.dark .text-slate-800 {
    color: #F8FAFC !important;
}

html.dark .text-slate-700,
html.dark .text-slate-600 {
    color: #CBD5E1 !important;
}

html.dark .text-slate-500,
html.dark .text-slate-400 {
    color: #94A3B8 !important;
}
```

---

## 9. Universal 4-Variable AI Generation Master Prompt

Use this single parameter-driven blueprint in **Google Stitch**, **v0.dev**, or **Cursor UI** to instantly generate any compliant tool screen:

```text
================================================================================
UNIVERSAL TIER C TOOL PAGE MASTER PROMPT FOR GOOGLE STITCH / V0
================================================================================

Create a modern, high-converting, single tool workspace page for "{TOOL_NAME}".

CONTEXT & DESIGN SYSTEM:
- Style: Modern Interactive Light Theme Glassmorphism with Dark Companion.
- Theme: Soft Slate Ice background (#F8FAFC) with subtle ambient pastel radial mists (#EEF2FF to #F3E8FF), translucent white glass cards (rgba(255,255,255,0.90)), crisp borders (rgba(226,232,240,0.85)), and backdrop-blur(16px).
- Accent: Electric Indigo (#4F46E5) to Royal Violet (#7C3AED) vibrant gradient with dynamic hover glow.
- Typography: Outfit (Headings 900 Black) & Inter (UI/Body 400-600) & JetBrains Mono (Code/Outputs).
- Layout: 5-Block Grid Container with responsive mobile/desktop layout.
- Vertical Rhythm: Top padding pt-32 (128px) with 64px breathing space below fixed navbar, space-y-10 (40px) gap to workspace card.

PAGE STRUCTURE (5-BLOCK ARCHITECTURE):

1. GLOBAL NAVIGATION HEADER:
   - Sticky glass navbar with logo ("Tool Shopee" with wrench badge), navigation links: [ All Tools, Categories ˅, Pricing, About Us, Blog, Contact, Admin Panel ], theme switcher (Moon/Sun toggle button), "Sign In" link, and primary gradient CTA button "Explore Tools".

2. TOOL HERO HEADER:
   - Floating glass breadcrumb pill: [ Home / {CATEGORY_NAME} / ● {TOOL_NAME} ]
   - Large 72px interactive gradient icon box with hover rotation and ambient glow.
   - Standardized bold title: "{TOOL_NAME}" (font-['Outfit'] 48px font-black).
   - Subtitle: "{TOOL_DESCRIPTION}" (18px clean high-legibility text).

3. INTERACTIVE TOOL WORKSPACE CANVAS (PRIMARY ACTION AREA):
   - INPUT PANEL: Render a {INPUT_COMPONENT_TYPE} with sample data loader and clear button.
   - ACTION TRIGGER BAR: Centered primary gradient CTA button "Process {TOOL_NAME}" with loading spinner state, accompanied by option toggles.
   - OUTPUT PANEL: Render a {OUTPUT_COMPONENT_TYPE} featuring instant action buttons [ Copy Output ], [ Download Result File ], and [ Share ].

4. EDUCATIONAL CONTENT & SEO SECTION (BELOW THE FOLD):
   - Section H2: "How to use {TOOL_NAME} in 3 Simple Steps" (Illustrated 1-2-3 step cards).
   - Section H2: "Key Features & Benefits of {TOOL_NAME}" (4-card feature grid).
   - Section H2: "Frequently Asked Questions" (Interactive accordion view with 4 common questions).

5. RELATED TOOLS CAROUSEL & FOOTER:
   - Horizontal scrolling carousel of 4 related tool cards from the same category.
   - Global multi-column footer with legal, API, and category links.
```

---

## 10. File & Directory Structure

```
TOOLSHOPE/ToolVerse_Admin_Screens/
├── backend/                  # Flask REST APIs, database models, routes, services
│   ├── app.py
│   ├── config/settings.py
│   ├── database/
│   ├── models/
│   ├── routes/
│   └── services/
├── frontend/                 # Client UI, templates, styles, scripts
│   ├── admin/                # Admin Studio Control Screens (Dark Cyber Glassmorphic)
│   ├── components/           # Shared modular sub-components (sidebar, header, modals, toast)
│   ├── public/               # Public Platform & Tool Templates (Light Mesh Theme)
│   │   ├── header.html       # Master Universal Navbar with Theme Switcher
│   │   ├── footer.html       # Master Universal Footer (Dual-Theme Enabled)
│   │   ├── home.html         # Homepage
│   │   ├── all-tools.html    # All Tools Registry
│   │   ├── pricing.html      # Pricing Plans
│   │   ├── tool_master_layout.html # Universal 5-Block Tool Master Layout
│   │   └── category-*.html   # 13 Category Hub Screens
│   ├── static/
│   │   ├── css/style.css     # Admin Cyber Theme Stylesheet
│   │   └── js/main.js        # Global Admin Scripts
│   └── base.html             # Admin Base Layout
├── tools/                    # 64 Modular Self-Contained Tool Packages
│   └── <Category>/<ToolName>/
│       ├── backend/
│       ├── frontend/
│       └── workspace.html    # Injected into tool_master_layout.html
├── design.md                 # THIS COMPREHENSIVE UNIVERSAL MASTER SPECIFICATION
├── DESIGN.md                 # Uppercase mirror copy
└── run.py                    # Root Application Launcher
```
