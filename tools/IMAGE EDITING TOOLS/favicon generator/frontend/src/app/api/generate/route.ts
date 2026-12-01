import { NextRequest, NextResponse } from 'next/server';
import sharp from 'sharp';
import pngToIco from 'png-to-ico';
import JSZip from 'jszip';
import { FAVICON_SIZES } from '@/types/favicon';
import { generateHtmlHeadCode, generateWebManifest } from '@/utils/file-helpers';

export async function POST(req: NextRequest) {
  try {
    const formData = await req.formData();
    const file = formData.get('image') as File | null;
    const cropX = parseInt((formData.get('cropX') as string) || '0', 10);
    const cropY = parseInt((formData.get('cropY') as string) || '0', 10);
    const cropWidth = parseInt((formData.get('cropWidth') as string) || '0', 10);
    const cropHeight = parseInt((formData.get('cropHeight') as string) || '0', 10);
    const appName = (formData.get('appName') as string) || 'My Web App';

    if (!file) {
      return NextResponse.json({ error: 'No image file provided.' }, { status: 400 });
    }

    const arrayBuffer = await file.arrayBuffer();
    const buffer = Buffer.from(arrayBuffer);

    let sharpInstance = sharp(buffer);
    const metadata = await sharpInstance.metadata();

    // Apply crop if specified
    if (cropWidth > 0 && cropHeight > 0 && metadata.width && metadata.height) {
      sharpInstance = sharpInstance.extract({
        left: Math.max(0, Math.min(cropX, metadata.width - 1)),
        top: Math.max(0, Math.min(cropY, metadata.height - 1)),
        width: Math.min(cropWidth, metadata.width - cropX),
        height: Math.min(cropHeight, metadata.height - cropY),
      });
    }

    // Generate PNG buffers for all sizes
    const generatedIcons = await Promise.all(
      FAVICON_SIZES.map(async (sizeObj) => {
        const resizedBuffer = await sharpInstance
          .clone()
          .resize(sizeObj.size, sizeObj.size, {
            fit: 'contain',
            background: { r: 0, g: 0, b: 0, alpha: 0 },
          })
          .png()
          .toBuffer();

        return {
          size: sizeObj.size,
          filename: sizeObj.filename,
          category: sizeObj.category,
          buffer: resizedBuffer,
          dataUrl: `data:image/png;base64,${resizedBuffer.toString('base64')}`,
        };
      })
    );

    // Generate favicon.ico using png-to-ico (16, 32, 48 sizes)
    const icoSizes = [16, 32, 48];
    const icoPngBuffers = generatedIcons
      .filter((icon) => icoSizes.includes(icon.size))
      .map((icon) => icon.buffer);

    let icoBuffer: Buffer;
    try {
      icoBuffer = await pngToIco(icoPngBuffers);
    } catch (icoErr) {
      console.warn('png-to-ico engine notice, falling back to PNG buffer', icoErr);
      icoBuffer = await sharpInstance
        .clone()
        .resize(32, 32)
        .png()
        .toBuffer();
    }

    const icoDataUrl = `data:image/x-icon;base64,${icoBuffer.toString('base64')}`;

    // Package into JSZip
    const zip = new JSZip();
    for (const icon of generatedIcons) {
      zip.file(icon.filename, icon.buffer);
    }
    zip.file('favicon.ico', icoBuffer);
    zip.file('site.webmanifest', generateWebManifest(appName));
    zip.file('html-code.html', generateHtmlHeadCode());

    const zipBuffer = await zip.generateAsync({ type: 'nodebuffer' });

    // Respond with JSON metadata and base64 payloads
    return NextResponse.json({
      success: true,
      icons: generatedIcons.map((i) => ({
        size: i.size,
        filename: i.filename,
        category: i.category,
        dataUrl: i.dataUrl,
        width: i.size,
        height: i.size,
        mimeType: 'image/png',
      })),
      icoDataUrl,
      zipBase64: zipBuffer.toString('base64'),
      manifestString: generateWebManifest(appName),
      htmlCode: generateHtmlHeadCode(),
    });
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : 'Failed to process favicon image.';
    console.error('API Error in /api/generate:', err);
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
