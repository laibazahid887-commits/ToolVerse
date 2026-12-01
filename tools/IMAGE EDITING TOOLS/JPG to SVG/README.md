# Production-Ready JPG to SVG Converter (Vectorify)

A fast, modern, production-ready web application that converts raster **JPG / JPEG** images into true vector **SVG** graphics using Potrace image tracing and Sharp image processing.

Built with **Next.js 15 (App Router)**, **TypeScript**, **Tailwind CSS**, and a **Node.js Express** backend server.

---

## 🌟 Key Features

1. **True Raster-to-Vector Path Tracing**:
   - Uses `potrace` and `sharp` to parse bitmap pixels into crisp, resolution-independent vector `<path>` XML markup.
   - Converts both Black & White (Monochrome) edge paths and Multi-color layer posterization.

2. **Advanced Quality & Image Tracing Controls**:
   - **Mode Selection**: Monochrome (Black & White) vs Full Color Mode.
   - **Quality Presets**: Low, Medium, and High tracing fidelity.
   - **Dynamic Thresholding**: 0 (Auto) to 255 cutoff levels.
   - **Posterization Steps**: 2 to 32 color layer paths.
   - **Background Removal**: Toggle transparent vector canvas.

3. **Drag & Drop Upload**:
   - Upload single or multiple `.jpg` / `.jpeg` files up to **20MB** per file.
   - Automatic pixel dimensions & file size inspection.

4. **Live SVG Vector Preview & Code Inspection**:
   - Side-by-side thumbnail vector previews with size savings percentage badge.
   - Interactive modal with zoom & pan vector view, checkerboard grid background toggle, raw XML code syntax display, and copy-to-clipboard.

5. **Batch Conversion & ZIP Export**:
   - One-click batch processing for multiple uploaded JPGs.
   - Bundled **ZIP download** containing all converted `.svg` vector files using `JSZip`.

6. **UI & Theme**:
   - High-contrast, clean white default design with smooth Dark Mode toggle support.
   - Fully responsive layout across desktop, tablet, and mobile devices.

7. **SEO Optimized**:
   - Dynamic metadata, Open Graph cards, Twitter cards, dynamic `sitemap.xml`, `robots.txt`, and Schema.org WebApplication structured JSON-LD data.

---

## 📂 Folder Structure

```
JPG to SVG Converter/
├── frontend/                     # Next.js 15 App Router Frontend
│   ├── app/                      # Next.js App Router (pages, layout, api, sitemap, robots)
│   │   ├── api/convert/route.ts  # Next.js API Route for vector tracing
│   │   ├── layout.tsx            # Root Layout with Metadata, SEO & Theme Provider
│   │   ├── page.tsx              # Main Converter Dashboard
│   │   ├── sitemap.ts            # Dynamic Sitemap
│   │   └── robots.ts             # Robots.txt route
│   ├── components/               # React Components
│   │   ├── Header.tsx            # Navigation header & theme toggle
│   │   ├── Footer.tsx            # SEO Footer
│   │   ├── Dropzone.tsx          # File uploader with validation
│   │   ├── ConversionControls.tsx# Tracing parameters control panel
│   │   ├── ImageCard.tsx         # Preview card & vector output
│   │   ├── SvgPreviewModal.tsx   # Live vector inspector & code viewer
│   │   ├── BatchActionBar.tsx    # Batch convert & ZIP download bar
│   │   └── ThemeProvider.tsx     # Light/Dark mode provider
│   ├── lib/                      # Utilities & ZIP bundler
│   │   └── utils.ts
│   ├── types/                    # TypeScript type definitions
│   │   └── index.ts
│   ├── public/                   # Static assets
│   ├── package.json
│   └── tailwind.config.ts
├── backend/                      # Node.js + Express Backend Engine
│   ├── src/
│   │   ├── server.ts             # Express server entrypoint
│   │   ├── routes/convert.ts     # Express upload & conversion route
│   │   └── services/tracer.ts    # Potrace + Sharp image tracing engine
│   ├── package.json
│   └── tsconfig.json
└── README.md                     # Documentation
```

---

## 🚀 Getting Started

### Prerequisites
- **Node.js**: v18.0.0 or higher
- **npm**: v9.0.0 or higher

---

### Step 1: Install Dependencies

#### Frontend:
```bash
cd frontend
npm install
```

#### Backend:
```bash
cd ../backend
npm install
```

---

### Step 2: Running Development Servers

#### Option A: Running Next.js Frontend (Includes Native API Route)
```bash
cd frontend
npm run dev
```
Open [http://localhost:3001](http://localhost:3001) in your browser.

#### Option B: Running Express Backend Service
```bash
cd backend
npm run dev
```
Backend API will start on [http://localhost:5001](http://localhost:5001).

---

## 🚢 Deployment to Vercel

1. Push your repository to GitHub.
2. Log in to [Vercel](https://vercel.com) and click **Add New Project**.
3. Select the repository and set the **Root Directory** to `frontend`.
4. Leave framework preset as **Next.js**.
5. Click **Deploy**.

---

## 🛡️ License

MIT License. Designed and engineered for high-performance vector processing.
