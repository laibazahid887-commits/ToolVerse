'use client';

import React, { useState } from 'react';
import { Download, FileArchive, CheckCircle, RefreshCcw } from 'lucide-react';
import { GeneratedIcon } from '@/types/favicon';
import { createFaviconZip } from '@/utils/zip-helpers';

interface DownloadSectionProps {
  icons: GeneratedIcon[];
  icoDataUrl: string;
  onReset: () => void;
}

export function DownloadSection({ icons, icoDataUrl, onReset }: DownloadSectionProps) {
  const [isZipping, setIsZipping] = useState(false);
  const [downloadSuccess, setDownloadSuccess] = useState(false);

  const handleDownloadZip = async () => {
    setIsZipping(true);
    setDownloadSuccess(false);

    try {
      const zipBlob = await createFaviconZip(icons, icoDataUrl);
      const url = URL.createObjectURL(zipBlob);

      const a = document.createElement('a');
      a.href = url;
      a.download = 'favicons-package.zip';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      setDownloadSuccess(true);
      setTimeout(() => setDownloadSuccess(false), 4000);
    } catch (err) {
      console.error('Failed to create ZIP package:', err);
    } finally {
      setIsZipping(false);
    }
  };

  return (
    <div className="w-full bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 border border-slate-800 rounded-3xl p-6 sm:p-8 text-white shadow-2xl space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="space-y-2 max-w-xl">
          <div className="flex items-center space-x-2">
            <div className="p-2 rounded-xl bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
              <FileArchive className="w-5 h-5" />
            </div>
            <h3 className="text-xl font-bold tracking-tight">Complete Favicon Package</h3>
          </div>
          <p className="text-sm text-slate-300">
            Download a ready-to-use ZIP archive containing all PNG icon sizes, multi-resolution{' '}
            <code className="text-indigo-300 font-mono">favicon.ico</code>,{' '}
            <code className="text-indigo-300 font-mono">site.webmanifest</code>, and installation guide.
          </p>
        </div>

        {/* Buttons */}
        <div className="flex flex-col sm:flex-row items-center gap-3">
          <button
            onClick={onReset}
            className="w-full sm:w-auto flex items-center justify-center space-x-2 px-5 py-3.5 rounded-2xl bg-slate-800/80 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-700/80 text-sm font-semibold transition-all"
          >
            <RefreshCcw className="w-4 h-4" />
            <span>Upload New Image</span>
          </button>

          <button
            onClick={handleDownloadZip}
            disabled={isZipping || icons.length === 0}
            className="w-full sm:w-auto flex items-center justify-center space-x-2.5 px-8 py-3.5 rounded-2xl bg-gradient-to-r from-indigo-500 to-violet-500 hover:from-indigo-400 hover:to-violet-400 text-white font-bold text-sm shadow-lg shadow-indigo-500/30 hover:shadow-indigo-500/50 disabled:opacity-50 transition-all duration-200"
          >
            {isZipping ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Bundling ZIP...</span>
              </>
            ) : downloadSuccess ? (
              <>
                <CheckCircle className="w-4 h-4 text-emerald-300" />
                <span>ZIP Downloaded!</span>
              </>
            ) : (
              <>
                <Download className="w-4 h-4" />
                <span>Download All (.ZIP)</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
