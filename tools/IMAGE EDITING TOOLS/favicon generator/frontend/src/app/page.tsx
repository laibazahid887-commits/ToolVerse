'use client';

import React, { useState } from 'react';
import { ImageUploader } from '@/components/ImageUploader';
import { ImageCropper } from '@/components/ImageCropper';
import { FaviconPreviewGrid } from '@/components/FaviconPreviewGrid';
import { DownloadSection } from '@/components/DownloadSection';
import {
  generateAllIconsCanvas,
  buildIcoDataUrlFromPngs,
  CropPixelArea,
} from '@/lib/favicon-generator';
import { GeneratedIcon } from '@/types/favicon';
import { Sparkles, Layers, Image as ImageIcon, CheckCircle } from 'lucide-react';

export default function Home() {
  const [selectedDataUrl, setSelectedDataUrl] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [cropArea, setCropArea] = useState<CropPixelArea | null>(null);

  const [isGenerating, setIsGenerating] = useState(false);
  const [generationProgress, setGenerationProgress] = useState<string>('');

  const [generatedIcons, setGeneratedIcons] = useState<GeneratedIcon[]>([]);
  const [icoDataUrl, setIcoDataUrl] = useState<string>('');

  const handleImageSelected = (dataUrl: string, file: File) => {
    setSelectedDataUrl(dataUrl);
    setSelectedFile(file);
    setGeneratedIcons([]);
    setIcoDataUrl('');
  };

  const handleGenerateFavicons = async () => {
    if (!selectedDataUrl) return;

    setIsGenerating(true);
    setGenerationProgress('Resizing images to target icon formats...');

    try {
      // First attempt API route processing for Sharp + png-to-ico
      let successFromApi = false;

      if (selectedFile) {
        try {
          const formData = new FormData();
          formData.append('image', selectedFile);
          if (cropArea) {
            formData.append('cropX', Math.round(cropArea.x).toString());
            formData.append('cropY', Math.round(cropArea.y).toString());
            formData.append('cropWidth', Math.round(cropArea.width).toString());
            formData.append('cropHeight', Math.round(cropArea.height).toString());
          }

          let res = await fetch('http://localhost:5000/api/generate', {
            method: 'POST',
            body: formData,
          }).catch(() => null);

          if (!res || !res.ok) {
            res = await fetch('/api/generate', {
              method: 'POST',
              body: formData,
            }).catch(() => null);
          }

          if (res && res.ok) {
            const data = await res.json();
            if (data.success && data.icons && data.icoDataUrl) {
              setGeneratedIcons(data.icons);
              setIcoDataUrl(data.icoDataUrl);
              successFromApi = true;
            }
          }
        } catch (apiErr) {
          console.warn('API route call failed, falling back to client canvas engine:', apiErr);
        }
      }

      // Fallback to client canvas rendering engine if API is unavailable or offline
      if (!successFromApi) {
        setGenerationProgress('Rendering high-DPI favicons via canvas...');
        const icons = await generateAllIconsCanvas(selectedDataUrl, cropArea);
        const ico = buildIcoDataUrlFromPngs(icons);

        setGeneratedIcons(icons);
        setIcoDataUrl(ico);
      }
    } catch (err) {
      console.error('Error generating favicons:', err);
    } finally {
      setIsGenerating(false);
      setGenerationProgress('');
    }
  };

  const handleReset = () => {
    setSelectedDataUrl(null);
    setSelectedFile(null);
    setCropArea(null);
    setGeneratedIcons([]);
    setIcoDataUrl('');
  };

  return (
    <div className="space-y-10">
      {/* Hero Header Banner */}
      <div className="text-center space-y-4 max-w-3xl mx-auto pt-4 pb-2">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-50 dark:bg-indigo-950/80 border border-indigo-200 dark:border-indigo-800 text-indigo-700 dark:text-indigo-300 text-xs font-semibold">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Professional Favicon & App Icon Generator</span>
        </div>

        <h1 className="text-3xl sm:text-5xl font-extrabold text-slate-900 dark:text-white tracking-tight">
          Generate Favicons for <br className="hidden sm:block" />
          <span className="bg-gradient-to-r from-indigo-600 via-violet-600 to-purple-600 bg-clip-text text-transparent">
            Desktop, iOS, Android & PWAs
          </span>
        </h1>

        <p className="text-sm sm:text-base text-slate-600 dark:text-slate-400 max-w-2xl mx-auto leading-relaxed">
          Upload any PNG, JPG, SVG, or WebP file. Crop, center, preview in real-time, and download your complete favicon package including multi-size <code className="text-indigo-600 dark:text-indigo-400 font-semibold">favicon.ico</code>.
        </p>
      </div>

      {/* Main Workflow Card */}
      <div className="space-y-8 max-w-4xl mx-auto">
        {!selectedDataUrl && (
          <div className="space-y-4">
            <ImageUploader onImageSelected={handleImageSelected} />
          </div>
        )}

        {/* Cropper & Controls Section */}
        {selectedDataUrl && generatedIcons.length === 0 && (
          <div className="space-y-6">
            <ImageCropper
              imageSrc={selectedDataUrl}
              onCropComplete={setCropArea}
              onGenerate={handleGenerateFavicons}
              isGenerating={isGenerating}
            />

            {/* Progress indicator */}
            {isGenerating && (
              <div className="p-4 rounded-2xl bg-indigo-50 dark:bg-indigo-950/50 border border-indigo-200 dark:border-indigo-800 text-indigo-900 dark:text-indigo-200 flex items-center space-x-3 text-sm">
                <div className="w-5 h-5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin shrink-0" />
                <span className="font-medium">{generationProgress || 'Generating favicons...'}</span>
              </div>
            )}
          </div>
        )}

        {/* Generated Favicons Output Section */}
        {generatedIcons.length > 0 && (
          <div className="space-y-10 animate-fade-in">
            {/* Download Action Bar */}
            <DownloadSection
              icons={generatedIcons}
              icoDataUrl={icoDataUrl}
              onReset={handleReset}
            />

            {/* Live Previews and Favicon Grid */}
            <FaviconPreviewGrid icons={generatedIcons} icoDataUrl={icoDataUrl} />
          </div>
        )}
      </div>
    </div>
  );
}
