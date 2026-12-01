import JSZip from 'jszip';
import { GeneratedIcon } from '@/types/favicon';
import { generateHtmlHeadCode, generateWebManifest } from './file-helpers';

export async function createFaviconZip(
  icons: GeneratedIcon[],
  icoDataUrl: string,
  appName = 'My Web App'
): Promise<Blob> {
  const zip = new JSZip();

  // Add individual PNG icons
  for (const icon of icons) {
    const base64Data = icon.dataUrl.split(',')[1];
    if (base64Data) {
      zip.file(icon.filename, base64Data, { base64: true });
    }
  }

  // Add favicon.ico
  if (icoDataUrl) {
    const icoBase64 = icoDataUrl.split(',')[1];
    if (icoBase64) {
      zip.file('favicon.ico', icoBase64, { base64: true });
    }
  }

  // Add site.webmanifest
  const manifestJson = generateWebManifest(appName);
  zip.file('site.webmanifest', manifestJson);

  // Add HTML code instructions snippet
  const htmlSnippet = generateHtmlHeadCode();
  zip.file(
    'html-instructions.html',
    `<!DOCTYPE html>
<html>
<head>
  <title>Favicon HTML Head Code</title>
</head>
<body>
  <h1>Copy and paste this into your HTML <head> section</h1>
  <pre><code>${htmlSnippet.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</code></pre>
</body>
</html>`
  );

  // Add README text file
  const readmeContent = `FAVICON PACK INSTRUCTIONS
=========================
Thank you for using Favicon Generator!

Files included in this archive:
- favicon.ico (16x16, 32x32, 48x48 multi-resolution icon file)
- favicon-16x16.png
- favicon-32x32.png
- favicon-48x48.png
- favicon-64x64.png
- favicon-96x96.png
- favicon-128x128.png
- apple-touch-icon.png (180x180 for iOS)
- android-chrome-192x192.png (for Android devices)
- android-chrome-512x512.png (for PWA splash screens)
- site.webmanifest
- html-instructions.html

INSTALLATION INSTRUCTIONS:
1. Upload all icon files and site.webmanifest to the root directory of your website (e.g. https://yourwebsite.com/).
2. Copy the HTML snippet from html-instructions.html into the <head> section of all your web pages.
3. Test your website favicon in modern desktop & mobile browsers.
`;
  zip.file('README.txt', readmeContent);

  // Generate ZIP archive blob
  return await zip.generateAsync({ type: 'blob' });
}
