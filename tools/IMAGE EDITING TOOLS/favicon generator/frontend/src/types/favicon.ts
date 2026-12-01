export interface FaviconSize {
  name: string;
  size: number;
  label: string;
  category: 'favicon' | 'apple' | 'android' | 'pwa';
  filename: string;
  description: string;
}

export interface GeneratedIcon {
  size: number;
  filename: string;
  dataUrl: string;
  width: number;
  height: number;
  category: string;
  mimeType: string;
}

export interface CropArea {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface CropPoint {
  x: number;
  y: number;
}

export interface GenerationProgress {
  step: string;
  percent: number;
}

export interface FaviconGenerationResult {
  icons: GeneratedIcon[];
  icoDataUrl: string;
  zipBlob?: Blob;
  manifestString: string;
  htmlCode: string;
}

export const FAVICON_SIZES: FaviconSize[] = [
  {
    name: '16x16',
    size: 16,
    label: '16 x 16',
    category: 'favicon',
    filename: 'favicon-16x16.png',
    description: 'Standard browser tab favicon',
  },
  {
    name: '32x32',
    size: 32,
    label: '32 x 32',
    category: 'favicon',
    filename: 'favicon-32x32.png',
    description: 'Standard browser favicon for high-DPI displays',
  },
  {
    name: '48x48',
    size: 48,
    label: '48 x 48',
    category: 'favicon',
    filename: 'favicon-48x48.png',
    description: 'Windows desktop shortcut favicon',
  },
  {
    name: '64x64',
    size: 64,
    label: '64 x 64',
    category: 'favicon',
    filename: 'favicon-64x64.png',
    description: 'High-resolution desktop icon',
  },
  {
    name: '96x96',
    size: 96,
    label: '96 x 96',
    category: 'favicon',
    filename: 'favicon-96x96.png',
    description: 'Google TV and high-density devices',
  },
  {
    name: '128x128',
    size: 128,
    label: '128 x 128',
    category: 'favicon',
    filename: 'favicon-128x128.png',
    description: 'Chrome Web Store icon',
  },
  {
    name: '180x180',
    size: 180,
    label: '180 x 180 (Apple)',
    category: 'apple',
    filename: 'apple-touch-icon.png',
    description: 'Apple Touch icon for iOS Home Screen',
  },
  {
    name: '192x192',
    size: 192,
    label: '192 x 192 (Android)',
    category: 'android',
    filename: 'android-chrome-192x192.png',
    description: 'Android Home Screen icon',
  },
  {
    name: '512x512',
    size: 512,
    label: '512 x 512 (PWA)',
    category: 'pwa',
    filename: 'android-chrome-512x512.png',
    description: 'Progressive Web App splash screen & store icon',
  },
];
