import { FAVICON_SIZES, GeneratedIcon, FaviconSize } from '@/types/favicon';

export interface CropPixelArea {
  x: number;
  y: number;
  width: number;
  height: number;
}

/**
 * Client-side canvas high-quality image resizing.
 */
export async function renderIconFromCanvas(
  imageSrc: string,
  cropArea: CropPixelArea | null,
  targetSize: FaviconSize
): Promise<GeneratedIcon> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';

    img.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = targetSize.size;
      canvas.height = targetSize.size;

      const ctx = canvas.getContext('2d');
      if (!ctx) {
        reject(new Error('Failed to get 2D context'));
        return;
      }

      // Enable high quality image smoothing
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'high';

      let sourceX = 0;
      let sourceY = 0;
      let sourceWidth = img.naturalWidth;
      let sourceHeight = img.naturalHeight;

      if (cropArea && cropArea.width > 0 && cropArea.height > 0) {
        sourceX = cropArea.x;
        sourceY = cropArea.y;
        sourceWidth = cropArea.width;
        sourceHeight = cropArea.height;
      }

      ctx.drawImage(
        img,
        sourceX,
        sourceY,
        sourceWidth,
        sourceHeight,
        0,
        0,
        targetSize.size,
        targetSize.size
      );

      const dataUrl = canvas.toDataURL('image/png');
      resolve({
        size: targetSize.size,
        filename: targetSize.filename,
        dataUrl,
        width: targetSize.size,
        height: targetSize.size,
        category: targetSize.category,
        mimeType: 'image/png',
      });
    };

    img.onerror = () => reject(new Error('Failed to load image for canvas render'));
    img.src = imageSrc;
  });
}

/**
 * Generates all PNG icon sizes in client canvas.
 */
export async function generateAllIconsCanvas(
  imageSrc: string,
  cropArea: CropPixelArea | null
): Promise<GeneratedIcon[]> {
  const iconPromises = FAVICON_SIZES.map((sizeObj) =>
    renderIconFromCanvas(imageSrc, cropArea, sizeObj)
  );

  return Promise.all(iconPromises);
}

/**
 * Client-side ICO generator from 16x16, 32x32, 48x48 PNG canvas data.
 * Constructs an authentic multi-icon ICO binary header format in browser.
 */
export function buildIcoDataUrlFromPngs(
  pngDataUrls: { size: number; dataUrl: string }[]
): string {
  // Sort target PNGs for ICO header
  const targetSizes = [16, 32, 48];
  const selectedPngs = pngDataUrls.filter((p) => targetSizes.includes(p.size));

  if (selectedPngs.length === 0 && pngDataUrls.length > 0) {
    selectedPngs.push(pngDataUrls[0]);
  }

  // Convert base64 PNG data URLs to Uint8Arrays
  const pngBuffers = selectedPngs.map((p) => {
    const base64 = p.dataUrl.split(',')[1];
    const binaryStr = atob(base64);
    const len = binaryStr.length;
    const bytes = new Uint8Array(len);
    for (let i = 0; i < len; i++) {
      bytes[i] = binaryStr.charCodeAt(i);
    }
    return {
      size: p.size,
      bytes,
    };
  });

  const numImages = pngBuffers.length;
  const headerSize = 6;
  const directorySize = 16 * numImages;
  
  let offset = headerSize + directorySize;

  // Calculate total ICO size
  let totalIcoSize = offset;
  for (const png of pngBuffers) {
    totalIcoSize += png.bytes.length;
  }

  const icoBuffer = new Uint8Array(totalIcoSize);
  const view = new DataView(icoBuffer.buffer);

  // Write ICO Header (6 bytes)
  view.setUint16(0, 0, true); // Reserved (0)
  view.setUint16(2, 1, true); // Image type (1 = ICO)
  view.setUint16(4, numImages, true); // Number of images

  // Write Directory Entries (16 bytes per image)
  let dirOffset = 6;
  let imgDataOffset = offset;

  for (const png of pngBuffers) {
    view.setUint8(dirOffset + 0, png.size >= 256 ? 0 : png.size); // Width
    view.setUint8(dirOffset + 1, png.size >= 256 ? 0 : png.size); // Height
    view.setUint8(dirOffset + 2, 0); // Palette colors
    view.setUint8(dirOffset + 3, 0); // Reserved
    view.setUint16(dirOffset + 4, 1, true); // Color planes
    view.setUint16(dirOffset + 6, 32, true); // Bits per pixel
    view.setUint32(dirOffset + 8, png.bytes.length, true); // Size of image data
    view.setUint32(dirOffset + 12, imgDataOffset, true); // Offset of image data

    // Copy PNG bytes into ICO buffer
    icoBuffer.set(png.bytes, imgDataOffset);

    dirOffset += 16;
    imgDataOffset += png.bytes.length;
  }

  // Convert Uint8Array to base64 data URL
  let binary = '';
  const len = icoBuffer.byteLength;
  for (let i = 0; i < len; i++) {
    binary += String.fromCharCode(icoBuffer[i]);
  }
  const icoBase64 = btoa(binary);

  return `data:image/x-icon;base64,${icoBase64}`;
}
