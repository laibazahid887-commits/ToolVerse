'use client';

import React from 'react';
import { Download, Globe, Smartphone, Image as ImageIcon } from 'lucide-react';
import { GeneratedIcon } from '@/types/favicon';

interface FaviconPreviewGridProps {
  icons: GeneratedIcon[];
  icoDataUrl: string;
}

export function FaviconPreviewGrid({ icons, icoDataUrl }: FaviconPreviewGridProps) {
  const downloadSingleIcon = (dataUrl: string, filename: string) => {
    const a = document.createElement('a');
    a.href = dataUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const getIcon = (size: number) => icons.find((i) => i.size === size);
  const icon16 = getIcon(16);
  const icon32 = getIcon(32);
  const icon180 = getIcon(180);
  const icon192 = getIcon(192);

  return (
    <div className="w-full space-y-8">
      {/* Real-World Mockups Section */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Browser Tab Mockup */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 shadow-sm space-y-4">
          <div className="flex items-center space-x-2 text-slate-500 dark:text-slate-400 text-xs font-bold uppercase tracking-wider">
            <Globe className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
            <span>Browser Tab Preview</span>
          </div>

          <div className="bg-slate-100 dark:bg-slate-950 rounded-2xl p-4 border border-slate-200/80 dark:border-slate-800">
            <div className="flex items-center space-x-2 bg-white dark:bg-slate-900 px-3.5 py-2 rounded-xl w-64 border border-slate-200 dark:border-slate-800 shadow-sm">
              {icon16?.dataUrl || icon32?.dataUrl ? (
                /* eslint-disable-next-line @next/next/no-img-element */
                <img
                  src={icon16?.dataUrl || icon32?.dataUrl}
                  alt="Tab Favicon"
                  className="w-4 h-4 rounded-sm object-contain"
                />
              ) : (
                <div className="w-4 h-4 rounded-sm bg-indigo-500/30" />
              )}
              <span className="text-xs font-semibold truncate text-slate-800 dark:text-slate-200">
                My Website Title - Home
              </span>
            </div>
          </div>
        </div>

        {/* Smartphone Home Screen Mockup */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 shadow-sm space-y-4">
          <div className="flex items-center space-x-2 text-slate-500 dark:text-slate-400 text-xs font-bold uppercase tracking-wider">
            <Smartphone className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
            <span>Mobile Home Screen Preview</span>
          </div>

          <div className="bg-slate-100 dark:bg-slate-950 rounded-2xl p-4 border border-slate-200/80 dark:border-slate-800 flex items-center justify-center">
            <div className="flex flex-col items-center space-y-2">
              <div className="w-16 h-16 rounded-2xl bg-white dark:bg-slate-900 p-1.5 shadow-md border border-slate-200 dark:border-slate-800 flex items-center justify-center overflow-hidden">
                {icon180?.dataUrl || icon192?.dataUrl ? (
                  /* eslint-disable-next-line @next/next/no-img-element */
                  <img
                    src={icon180?.dataUrl || icon192?.dataUrl}
                    alt="App Touch Icon"
                    className="w-full h-full rounded-xl object-contain"
                  />
                ) : (
                  <ImageIcon className="w-8 h-8 text-slate-400" />
                )}
              </div>
              <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">My App</span>
            </div>
          </div>
        </div>
      </div>

      {/* Favicons Grid Section */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 shadow-sm space-y-6">
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-4">
          <div>
            <h3 className="font-bold text-xl text-slate-900 dark:text-white">
              Generated Icon Grid
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Download individual sizes or inspect resolution outputs
            </p>
          </div>
          <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
            {icons.length + (icoDataUrl ? 1 : 0)} Icons Ready
          </span>
        </div>

        {/* Special favicon.ico card */}
        {icoDataUrl && (
          <div className="p-5 rounded-2xl bg-indigo-50/70 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-800/60 flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 rounded-xl bg-white dark:bg-slate-900 border border-indigo-200 dark:border-indigo-800 flex items-center justify-center p-2 shadow-sm">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={icoDataUrl} alt="favicon.ico" className="w-8 h-8 object-contain" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <span className="font-bold text-base text-slate-900 dark:text-white">
                    favicon.ico
                  </span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-600 text-white">
                    MULTI-SIZE ICO
                  </span>
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-400">
                  Legacy & modern browser multi-resolution file (16x16, 32x32, 48x48)
                </p>
              </div>
            </div>

            <button
              onClick={() => downloadSingleIcon(icoDataUrl, 'favicon.ico')}
              className="flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs transition-colors shadow-sm cursor-pointer"
            >
              <Download className="w-4 h-4" />
              <span>Download ICO</span>
            </button>
          </div>
        )}

        {/* PNG Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {icons.map((icon) => (
            <div
              key={icon.filename}
              className="flex flex-col items-center justify-between p-4 rounded-2xl bg-white dark:bg-slate-800/40 border border-slate-200 dark:border-slate-800 hover:border-indigo-400 dark:hover:border-indigo-600 shadow-xs hover:shadow-md transition-all duration-200"
            >
              {/* Preview image box */}
              <div className="w-20 h-20 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-100 dark:border-slate-800 flex items-center justify-center p-2 shadow-inner mb-3 overflow-hidden">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={icon.dataUrl}
                  alt={icon.filename}
                  style={{ width: Math.min(icon.size, 64), height: Math.min(icon.size, 64) }}
                  className="object-contain"
                />
              </div>

              {/* Specs */}
              <div className="text-center w-full mb-3 space-y-0.5">
                <span className="font-bold text-sm text-slate-900 dark:text-white block">
                  {icon.size} x {icon.size}
                </span>
                <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400 block truncate">
                  {icon.filename}
                </span>
              </div>

              {/* Individual Download */}
              <button
                onClick={() => downloadSingleIcon(icon.dataUrl, icon.filename)}
                className="w-full flex items-center justify-center space-x-1.5 py-2 px-3 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 font-bold text-xs hover:bg-indigo-600 hover:text-white hover:border-indigo-600 transition-colors cursor-pointer"
              >
                <Download className="w-3.5 h-3.5" />
                <span>PNG</span>
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
