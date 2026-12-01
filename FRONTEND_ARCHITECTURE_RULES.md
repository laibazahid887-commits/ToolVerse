# ToolVerse — Frontend Component Architecture & Coding Rules

> **MANDATORY RULE FOR ALL DEVELOPERS & AGENTS:**
> To keep the ToolVerse codebase clean, maintainable, and prevent unintended bugs, all frontend pages MUST follow this modular component architecture.

---

## 1. Core Principles

### Rule A: No Monolithic HTML Files (>150 Lines)
- Never place an entire page's HTML, CSS, and scripts inside a single monolithic file.
- Break every page down into self-contained, single-purpose partial components.
- Main page files act exclusively as **orchestrators** that reference their sub-components using Jinja2 `{% include 'public/components/<folder>/<component>.html' %}` or `{% include 'admin/components/<folder>/<component>.html' %}`.

### Rule B: Isolated Component Directory Structure
All public frontend components live in `frontend/public/components/`, and all admin components live in `frontend/admin/components/`:

```text
frontend/
├── public/
│   ├── home/index.html            <-- Main Home Landing Page
│   ├── all_tools/index.html       <-- All Tools Directory
│   ├── pricing/index.html         <-- Pricing & Plans Page
│   ├── about/index.html           <-- About Mission & Values
│   ├── contact/index.html         <-- Contact & Support Page
│   ├── blog/index.html            <-- Blog Insights List
│   ├── blog_detail/index.html     <-- Single Post Article Reader
│   ├── dashboard/index.html       <-- User Dashboard
│   ├── screens_launcher/index.html<-- 25-Screens Showcase Launcher
│   ├── login/index.html           <-- User / Admin Sign In
│   ├── register/index.html        <-- User Registration
│   ├── forgot_password/index.html <-- Password Reset
│   ├── privacy/index.html         <-- Privacy Policy
│   ├── terms/index.html           <-- Terms of Service
│   ├── security/index.html        <-- Security Shield Page
│   ├── categories/                <-- Dedicated Category Hub Folders:
│   │   ├── pdf_tools/index.html
│   │   ├── backlinks/index.html
│   │   ├── calculators/index.html
│   │   ├── design_studio/index.html
│   │   ├── development/index.html
│   │   ├── domains/index.html
│   │   ├── image_editing/index.html
│   │   ├── keywords/index.html
│   │   ├── meta_tags/index.html
│   │   ├── text_analysis/index.html
│   │   ├── utilities/index.html
│   │   ├── web_management/index.html
│   │   └── web_tracking/index.html
│   ├── components/                <-- Sub-components for all pages
│   ├── header.html                <-- Universal navbar include
│   └── footer.html                <-- Universal footer include
│
└── admin/
    ├── dashboard/index.html       <-- Dashboard Telemetry Orchestrator
    ├── users/index.html           <-- User Management & Delegation Orchestrator
    ├── settings/index.html        <-- Global Configuration Studio Orchestrator
    ├── tools_directory/index.html <-- Tools Registry Manager Orchestrator
    ├── categories/index.html      <-- Category Hubs Orchestrator
    ├── blog_posts/index.html      <-- Blog Management Orchestrator
    ├── blog_compose/index.html    <-- AI Intelligence Article Studio Orchestrator
    ├── page_builder/index.html    <-- CMS & Page Editor Orchestrator
    └── components/                <-- Sub-components for all admin screens
        ├── dashboard/
        ├── users/
        ├── settings/
        ├── tools_directory/
        ├── categories/
        ├── blog_posts/
        ├── blog_compose/
        └── page_builder/
```

### Rule C: Isolated Editing
- When modifying a specific section (e.g. FAQ, Hero, Tasks Board, or Pricing Cards), **ONLY edit the corresponding component file** in `components/<folder>/`.
- Do not modify unrelated components or the parent orchestrator file unless adding or removing an entire section.

### Rule D: Strict Tools Directory Boundary
- The `tools/` directory and all individual tool logic files MUST NEVER be modified or refactored as part of frontend structure maintenance.

---

## 2. Standard Public Page Orchestrator Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
    {% include "public/components/shared/head_meta.html" %}
    <title>Page Title — ToolVerse</title>
</head>
<body class="min-h-screen flex flex-col justify-between selection:bg-indigo-500 selection:text-white">

    <!-- Ambient Glowing Background Effect -->
    {% include "public/components/shared/ambient_bg.html" %}

    <!-- Top Announcement Banner -->
    {% include "public/components/shared/announcement_bar.html" %}

    <!-- Master Header / Navbar -->
    {% include "public/header.html" %}

    <!-- Page Specific Components -->
    <main class="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 pb-16 space-y-12">
        {% include "public/components/<page_folder>/section_1.html" %}
        {% include "public/components/<page_folder>/section_2.html" %}
        {% include "public/components/<page_folder>/section_3.html" %}
    </main>

    <!-- Master Footer -->
    {% include "public/footer.html" %}

    <!-- Page Specific Scripts -->
    {% include "public/components/<page_folder>/page_scripts.html" %}
</body>
</html>
```

---

## 3. Standard Admin Page Orchestrator Template

```html
{% extends "base.html" %}

{% block title %}Screen Title — ToolVerse Admin{% endblock %}

{% block content %}
<div class="space-y-6">
    {% include "admin/components/<page_folder>/header_actions.html" %}
    {% include "admin/components/<page_folder>/main_content.html" %}
    {% include "admin/components/<page_folder>/modals.html" %}
</div>
{% endblock %}

{% block extra_scripts %}
{% include "admin/components/<page_folder>/page_scripts.html" %}
{% endblock %}
```
