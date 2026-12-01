import { Metadata } from 'next';

export const siteConfig = {
  name: 'Favicon Generator',
  description: 'Free online Favicon Generator. Create crisp, multi-size favicons (16x16, 32x32, 180x180 Apple, Android, PWA, favicon.ico) from JPG, PNG, SVG, and WebP images instantly.',
  url: 'https://favicon-generator-app.vercel.app',
  ogImage: '/og-image.png',
  keywords: [
    'favicon generator',
    'favicon.ico generator',
    'convert PNG to favicon',
    'convert SVG to favicon',
    'apple touch icon generator',
    'android icon generator',
    'pwa icon maker',
    'free favicon creator',
    'image cropper favicon',
  ],
};

export const defaultMetadata: Metadata = {
  metadataBase: new URL(siteConfig.url),
  title: `${siteConfig.name} - Free Multi-Size Favicon & App Icon Maker`,
  description: siteConfig.description,
  keywords: siteConfig.keywords,
  authors: [{ name: 'Favicon Generator Team' }],
  creator: 'Favicon Generator',
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: siteConfig.url,
    title: siteConfig.name,
    description: siteConfig.description,
    siteName: siteConfig.name,
    images: [
      {
        url: siteConfig.ogImage,
        width: 1200,
        height: 630,
        alt: 'Favicon Generator Online Tool',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: siteConfig.name,
    description: siteConfig.description,
    images: [siteConfig.ogImage],
  },
  robots: {
    index: true,
    follow: true,
  },
};

export function getStructuredDataSchema() {
  return {
    '@context': 'https://schema.org',
    '@type': 'WebApplication',
    name: siteConfig.name,
    url: siteConfig.url,
    description: siteConfig.description,
    applicationCategory: 'MultimediaApplication',
    operatingSystem: 'Any',
    offers: {
      '@type': 'Offer',
      price: '0',
      priceCurrency: 'USD',
    },
    featureList: [
      'Upload PNG, JPG, SVG, WebP up to 10MB',
      'Interactive crop, zoom, and rotate',
      'Generates 16x16, 32x32, 48x48, 64x64, 96x96, 128x128, 180x180 Apple, 192x192 Android, 512x512 PWA icons',
      'Generates multi-resolution favicon.ico',
      'ZIP Archive export & HTML link code generation',
    ],
  };
}
