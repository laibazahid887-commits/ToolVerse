# Vectorify - Production-Ready JPEG to SVG Converter

A full-stack, production-grade **JPEG to SVG Converter** web application that transforms raster JPG and JPEG images into clean, scalable vector graphics (SVG) using true image curve tracing algorithms (`potrace`, layer posterization, and canvas vectorization).

---

## 🌟 Key Features

1. **True Raster-to-Vector Image Tracing**
   - Generates real, editable SVG `<path>` elements.
   - Preserves crisp edges, curves, and shapes.

2. **Tracing Controls**
   - **Quality Presets**: Low (Fast), Medium (Balanced), High (Detailed).
   - **Mode Selection**: Black & White (Monochrome trace) vs Multi-Color Mode (2 to 16 posterized colors).
   - **Custom Noise & Curve Controls**: Turd size, threshold, and curve tolerance sliders.
   - **Background Handling**: Transparent vector output or solid background color picker.

3. **Upload & Batch Processing**
   - Drag and drop interface powered by `react-dropzone`.
   - Supports `.jpg` and `.jpeg` formats.
   - Enforces strict 20MB file size validation.
   - Download individual `.svg` files or batch download as compressed `.zip` via `JSZip`.

4. **Modern UI & Aesthetic**
   - Modern "White/Clean" primary design aesthetic with dark mode toggle support.
   - Real-time SVG preview, zoom, raw code viewer, copy to clipboard.
   - Interactive side-by-side original JPEG vs generated SVG comparison slider.
   - Real-time toast notifications and progress badges.

5. **SEO & Production Optimized**
   - Dynamic OpenGraph metadata, Twitter cards, Schema.org JSON-LD structured data, `sitemap.xml`, and `robots.txt`.

---

## 📁 Project Structure

```
c:\Users\HP\OneDrive\Desktop\jpeg to svg\
├── frontend/             # Next.js 15 App Router Frontend (TypeScript + Tailwind CSS)
│   ├── app/              # Next.app layout, home page, globals.css, sitemap & robots
│   ├── components/       # UI Components (Dropzone, Controls, Previews, Batch, Toasts)
│   ├── lib/              # Utility helpers, client-side vector tracer, zip generator
│   └── types/            # TypeScript type definitions
└── backend/              # Node.js + Express + Potrace + Sharp API Backend Server
    └── src/              # Server routes, vector tracer service, color quantizer
```

---

## 🛠️ Installation & Setup

### Prerequisites
- Node.js 18+ installed on your machine
- npm or yarn package manager

---

### Step 1: Install Dependencies

#### Frontend Setup:
```bash
cd frontend
npm install
```

#### Backend Setup:
```bash
cd ../backend
npm install
```

---

### Step 2: Running Development Servers

#### Start Frontend (Next.js 15):
```bash
cd frontend
npm run dev
```
Open [http://localhost:3005](http://localhost:3005) in your browser.

#### Start Backend (Express API Server):
```bash
cd backend
npm run dev
```
The API server will run on [http://localhost:5000](http://localhost:5000).

---

## 🚢 Deployment Guide

### Deploying Frontend on Vercel
1. Push your repository to GitHub.
2. Import the `frontend` folder into Vercel.
3. Vercel automatically detects Next.js 15 App Router. Click **Deploy**.

### Deploying Backend on Render / Railway / Heroku
1. Import the `backend` folder into your preferred cloud platform.
2. Set Build Command: `npm run build`
3. Set Start Command: `npm run start`

---

## 📄 License
MIT License. Built for production excellence.
