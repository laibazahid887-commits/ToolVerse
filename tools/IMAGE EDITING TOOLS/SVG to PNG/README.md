# SVG to PNG Converter

High-performance, full-stack application to convert SVG (Scalable Vector Graphics) files into raster PNG images with customizable resolution, background color, scaling, and high DPI rendering.

## Project Architecture

- **`frontend/`**: Next.js 15 App Router application with Tailwind CSS, Lucide icons, live side-by-side vector/raster preview, resolution scale presets (1x, 2x, 4x, 8x, HD, 4K), batch conversion, and instant offline browser Canvas fallback.
- **`backend/`**: Node.js & Express API server powered by `sharp` for server-side high-DPI vector rendering, density configuration, background transparency handling, and batch API endpoints.

## Features

- **Single & Batch SVG Conversion**: Convert single SVG files, pasted raw SVG strings, or multiple SVGs simultaneously.
- **Custom Scaling & Resolutions**: Presets for 1x, 2x, 4x, 8x scaling, standard HD/4K presets, or custom pixel width and height.
- **Background Color Options**: Transparent, White, Black, or custom Hex background colors.
- **Offline & API Dual Engine**: Works seamlessly in client-only mode via browser Canvas rendering or high-precision Sharp backend processing.
- **Download Options**: Individual PNG downloads, base64 data URL copying, and batch ZIP archive export.

## Quick Start

### Backend
```bash
cd backend
npm install
npm run dev
```
Backend runs on `http://localhost:5000`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs on `http://localhost:3000`.
