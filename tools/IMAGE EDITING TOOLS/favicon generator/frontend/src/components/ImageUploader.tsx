'use client';

import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, AlertCircle, CheckCircle2 } from 'lucide-react';
import { validateImageFile, formatFileSize, fileToDataUrl } from '@/utils/file-helpers';

interface ImageUploaderProps {
  onImageSelected: (dataUrl: string, file: File) => void;
}

export function ImageUploader({ onImageSelected }: ImageUploaderProps) {
  const [error, setError] = useState<string | null>(null);
  const [selectedFileInfo, setSelectedFileInfo] = useState<{
    name: string;
    size: string;
    type: string;
  } | null>(null);

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      setError(null);
      if (!acceptedFiles || acceptedFiles.length === 0) return;

      const file = acceptedFiles[0];
      const validation = validateImageFile(file);

      if (!validation.valid) {
        setError(validation.error || 'Invalid image file.');
        return;
      }

      try {
        const dataUrl = await fileToDataUrl(file);
        setSelectedFileInfo({
          name: file.name,
          size: formatFileSize(file.size),
          type: file.type.replace('image/', '').toUpperCase(),
        });
        onImageSelected(dataUrl, file);
      } catch (err) {
        setError('Failed to read image file. Please try another image.');
      }
    },
    [onImageSelected]
  );

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/svg+xml': ['.svg'],
      'image/webp': ['.webp'],
    },
    maxFiles: 1,
    multiple: false,
  });

  return (
    <div className="w-full space-y-4">
      {/* Large Drag and Drop Upload Area */}
      <div
        {...getRootProps()}
        className={`relative border-2 border-dashed rounded-3xl p-10 sm:p-14 text-center cursor-pointer transition-all duration-300 ${
          isDragActive
            ? 'border-indigo-600 bg-indigo-50/60 dark:bg-indigo-950/40 scale-[1.01]'
            : isDragReject
            ? 'border-red-500 bg-red-50/60 dark:bg-red-950/40'
            : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 hover:border-indigo-500 dark:hover:border-indigo-600 hover:bg-slate-50/80 dark:hover:bg-slate-850 shadow-sm hover:shadow-md'
        }`}
      >
        <input {...getInputProps()} />

        <div className="flex flex-col items-center justify-center space-y-4">
          <div className="h-16 w-16 rounded-2xl bg-indigo-50 dark:bg-indigo-950/80 border border-indigo-100 dark:border-indigo-900 flex items-center justify-center text-indigo-600 dark:text-indigo-400 shadow-sm group-hover:scale-110 transition-transform duration-300">
            <Upload className="w-8 h-8" />
          </div>

          <div className="space-y-1.5 max-w-md">
            <h3 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
              {isDragActive ? 'Drop image here' : 'Upload your logo or image'}
            </h3>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Drag & drop your file here, or{' '}
              <span className="text-indigo-600 dark:text-indigo-400 font-bold underline underline-offset-4">
                browse computer
              </span>
            </p>
          </div>

          {/* Supported Format Pills */}
          <div className="flex flex-wrap items-center justify-center gap-2 pt-2">
            {['PNG', 'JPG', 'SVG', 'WEBP'].map((fmt) => (
              <span
                key={fmt}
                className="px-3 py-1 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200/80 dark:border-slate-700"
              >
                {fmt}
              </span>
            ))}
            <span className="px-3 py-1 rounded-xl text-xs font-semibold bg-indigo-50 dark:bg-indigo-950 text-indigo-700 dark:text-indigo-300 border border-indigo-200/60 dark:border-indigo-800">
              Max 10 MB
            </span>
          </div>
        </div>
      </div>

      {/* Selected File Confirmation */}
      {selectedFileInfo && !error && (
        <div className="flex items-center justify-between p-4 rounded-2xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200">
          <div className="flex items-center space-x-3 truncate">
            <CheckCircle2 className="w-5 h-5 text-emerald-600 dark:text-emerald-400 shrink-0" />
            <div className="truncate text-sm">
              <span className="font-semibold truncate block text-slate-900 dark:text-white">
                {selectedFileInfo.name}
              </span>
              <span className="text-xs text-emerald-700 dark:text-emerald-300 font-medium">
                {selectedFileInfo.type} • {selectedFileInfo.size}
              </span>
            </div>
          </div>
          <span className="text-xs font-bold px-3 py-1.5 rounded-xl bg-emerald-200/70 dark:bg-emerald-900/60 text-emerald-900 dark:text-emerald-100">
            Image Loaded
          </span>
        </div>
      )}

      {/* Error Alert */}
      {error && (
        <div className="flex items-start space-x-3 p-4 rounded-2xl bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-800 text-red-900 dark:text-red-300 text-sm">
          <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Upload Failed</p>
            <p className="text-xs text-red-700 dark:text-red-400 mt-0.5">{error}</p>
          </div>
        </div>
      )}
    </div>
  );
}
