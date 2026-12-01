# PNG to SVG Converter - Full Stack Web Application

A fast, modern, and production-ready **PNG to SVG Converter** built with Next.js 15 (App Router), TypeScript, Tailwind CSS, and Node.js Express. It converts raster PNG images into true, scalable, editable vector SVG paths using Potrace & ImageTracer.js image tracing algorithms (not raster embedding).

![PNG to SVG Converter](https://png-to-svg-converter.vercel.app/og-image.png)

## ✨ Core Features

- 📤 **Drag and Drop Upload**: Supports PNG files up to 20MB with real-time MIME type and size validation.
- 🎨 **True Vector Tracing Engine**:
  - **Full Color Mode**: Quantizes 2 to 64 palette colors and outputs distinct vector paths.
  - **Black & White Mode**: Monochrome curve tracing with customizable contrast threshold.
  - **Transparency Preservation**: Preserves alpha transparency from PNG source images.
- ⚡ **Dual Tracing System**: High-speed client-side browser tracing engine + server-side Node.js tracing API.
- 🔍 **Live SVG Preview**: Interactive side-by-side PNG vs SVG path inspector, path counter, and file size comparison.
- 📦 **Batch Conversion & ZIP Export**: Convert multiple PNG files simultaneously and download all vector SVGs in a single ZIP package.
- 🌓 **Dark / Light Mode**: Sleek glassmorphism UI with seamless theme switcher.
- 🚀 **Production & SEO Ready**: OpenGraph metadata, Twitter cards, Schema.org JSON-LD, `robots.txt`, and `sitemap.ts`.

---

## 📁 Project Architecture

```
PNG to SVG/
├── frontend/                 # Next.js 15 App Router Frontend
│   ├── app/                  # App pages, Next.js API route proxy, layout & SEO
│   ├── components/           # Reusable UI components (Dropzone, Preview, Settings, Batch)
│   ├── lib/                  # Client-side ImageTracer engine, ZIP exporter, utilities
│   ├── types/                # TypeScript interface definitions
│   └── package.json
└── backend/                  # Node.js Express Backend
    ├── src/
    │   ├── routes/           # Conversion API endpoints (/api/convert, /api/convert-batch)
    │   ├── services/         # Sharp pre-processing & Potrace/ImageTracer conversion service
    │   └── index.ts          # Server initialization
    └── package.json
```

---

## 🛠️ Installation & Setup Guide

### 1. Prerequisites
- Node.js `^18.18.0` or `^20.0.0`
- `npm` or `yarn` / `pnpm`

### 2. Running the Frontend (Next.js 15)

```bash
cd frontend
npm install
npm run dev
```
The frontend will launch locally at `http://localhost:3000`.

### 3. Running the Backend (Node.js Express)

```bash
cd backend
npm install
npm run dev
```
The backend API server will run locally at `http://localhost:5000`.

---

## 🌐 Environment Variables

### Frontend (`frontend/.env.local`)
```env
NEXT_PUBLIC_SITE_URL=https://png-to-svg-converter.vercel.app
BACKEND_API_URL=http://localhost:5000/api/convert
```

### Backend (`backend/.env`)
```env
PORT=5000
NODE_ENV=development
```

---

## 🚀 Deployment

### Deploying Frontend to Vercel
1. Push your repository to GitHub / GitLab.
2. Import `frontend/` directory on [Vercel](https://vercel.com).
3. Set Framework Preset to **Next.js**.
4. Deploy!

### Deploying Backend to Render / Railway / Render
1. Create a new Web Service pointing to the `backend/` directory.
2. Set Build Command: `npm install && npm run build`
3. Set Start Command: `npm start`
4. Set Environment Port to `5000`.

---

## 🛡️ License

MIT License. Designed and engineered for high-performance vector graphics conversion.
