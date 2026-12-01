# SVG to PNG Backend Engine

High-performance Express + TypeScript API server utilizing `sharp` for converting vector SVG inputs to high-resolution PNG images.

## Features
- Multer file upload handling for single & batch SVG processing.
- Supports custom resolution scale factors (1x, 2x, 4x, 8x), custom width/height dimensions, DPI rendering density, background color options (transparent, solid hex, black/white), and compression settings.
- Health check route `/health`.
