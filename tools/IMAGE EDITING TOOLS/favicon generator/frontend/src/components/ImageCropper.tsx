'use client';

import React, { useState, useCallback } from 'react';
import Cropper, { Area, Point } from 'react-easy-crop';
import { ZoomIn, RotateCw, RefreshCw, Check, Crop as CropIcon } from 'lucide-react';
import { CropPixelArea } from '@/lib/favicon-generator';

interface ImageCropperProps {
  imageSrc: string;
  onCropComplete: (cropPixelArea: CropPixelArea) => void;
  onGenerate: () => void;
  isGenerating?: boolean;
}

export function ImageCropper({
  imageSrc,
  onCropComplete,
  onGenerate,
  isGenerating = false,
}: ImageCropperProps) {
  const [crop, setCrop] = useState<Point>({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);

  const handleCropComplete = useCallback(
    (_croppedArea: Area, croppedAreaPixels: Area) => {
      onCropComplete({
        x: croppedAreaPixels.x,
        y: croppedAreaPixels.y,
        width: croppedAreaPixels.width,
        height: croppedAreaPixels.height,
      });
    },
    [onCropComplete]
  );

  const handleRotate = () => {
    setRotation((prev) => (prev + 90) % 360);
  };

  const handleReset = () => {
    setCrop({ x: 0, y: 0 });
    setZoom(1);
    setRotation(0);
  };

  return (
    <div className="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 shadow-sm space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <div className="p-2 rounded-xl bg-indigo-50 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-400">
            <CropIcon className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 dark:text-white">Crop & Center Image</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Drag to position, zoom, or rotate to fit 1:1 square aspect ratio
            </p>
          </div>
        </div>

        <button
          onClick={handleReset}
          className="flex items-center space-x-1 px-3 py-1.5 rounded-xl text-xs font-medium border border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Reset</span>
        </button>
      </div>

      {/* Cropper Container */}
      <div className="relative w-full h-72 sm:h-80 rounded-2xl overflow-hidden bg-slate-950/90 border border-slate-800 shadow-inner">
        <Cropper
          image={imageSrc}
          crop={crop}
          zoom={zoom}
          rotation={rotation}
          aspect={1}
          onCropChange={setCrop}
          onCropComplete={handleCropComplete}
          onZoomChange={setZoom}
          showGrid={true}
        />
      </div>

      {/* Controls Bar */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center pt-2">
        {/* Zoom Slider */}
        <div className="flex items-center space-x-3 bg-slate-50 dark:bg-slate-800/50 p-3 rounded-2xl border border-slate-200 dark:border-slate-800">
          <ZoomIn className="w-4 h-4 text-slate-500 dark:text-slate-400 shrink-0" />
          <span className="text-xs font-semibold text-slate-600 dark:text-slate-400 w-12">
            Zoom
          </span>
          <input
            type="range"
            min={1}
            max={3}
            step={0.05}
            value={zoom}
            onChange={(e) => setZoom(Number(e.target.value))}
            className="w-full h-1.5 bg-slate-200 dark:bg-slate-700 rounded-lg appearance-none cursor-pointer accent-indigo-600"
          />
          <span className="text-xs font-mono font-medium text-slate-700 dark:text-slate-300 shrink-0">
            {zoom.toFixed(1)}x
          </span>
        </div>

        {/* Rotate Button */}
        <div className="flex items-center space-x-2">
          <button
            onClick={handleRotate}
            className="flex-1 flex items-center justify-center space-x-2 p-3 rounded-2xl bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 font-medium text-xs hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          >
            <RotateCw className="w-4 h-4 text-slate-500 dark:text-slate-400" />
            <span>Rotate 90°</span>
          </button>
        </div>
      </div>

      {/* Generate Favicons Button */}
      <div className="pt-2">
        <button
          onClick={onGenerate}
          disabled={isGenerating}
          className="w-full flex items-center justify-center space-x-2 py-4 px-6 rounded-2xl bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white font-bold shadow-lg shadow-indigo-500/25 hover:shadow-indigo-500/40 disabled:opacity-50 transition-all duration-200"
        >
          {isGenerating ? (
            <>
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              <span>Processing Favicons...</span>
            </>
          ) : (
            <>
              <Check className="w-5 h-5" />
              <span>Generate All Favicon Sizes</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
}
