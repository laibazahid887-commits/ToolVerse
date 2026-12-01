'use client';

import React from 'react';
import { Layers, ShieldCheck, Zap, Heart } from 'lucide-react';

export function Footer() {
  return (
    <footer className="w-full border-t border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-950 mt-16 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-12">
        {/* Features highlight */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="flex items-start space-x-4 p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-xs">
            <div className="p-3 rounded-xl bg-indigo-50 dark:bg-indigo-950 text-indigo-600 dark:text-indigo-400 shrink-0">
              <Zap className="w-5 h-5" />
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                Instant Multi-Size Export
              </h4>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Generates 16x16 up to 512x512 icons, Apple Touch, Android Chrome, and multi-layered favicon.ico.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-4 p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-xs">
            <div className="p-3 rounded-xl bg-violet-50 dark:bg-violet-950 text-violet-600 dark:text-violet-400 shrink-0">
              <Layers className="w-5 h-5" />
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                Visual Interactive Crop
              </h4>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Position, zoom, and rotate any JPG, PNG, SVG, or WebP file to achieve perfect 1:1 ratio alignment.
              </p>
            </div>
          </div>

          <div className="flex items-start space-x-4 p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 shadow-xs">
            <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-950 text-emerald-600 dark:text-emerald-400 shrink-0">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-sm text-slate-900 dark:text-white">
                100% Private & Free
              </h4>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Processing happens smoothly in your browser with optional high-fidelity server Sharp generation.
              </p>
            </div>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row items-center justify-between pt-6 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-500 dark:text-slate-400">
          <p>© {new Date().getFullYear()} Favicon Generator. All rights reserved.</p>
          <p className="flex items-center space-x-1 mt-2 sm:mt-0">
            <span>Built with Next.js 15, TypeScript & Tailwind CSS</span>
            <Heart className="w-3.5 h-3.5 text-red-500 inline fill-red-500" />
          </p>
        </div>
      </div>
    </footer>
  );
}
