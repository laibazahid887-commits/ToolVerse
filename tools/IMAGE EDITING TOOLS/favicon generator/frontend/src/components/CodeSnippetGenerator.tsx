'use client';

import React, { useState } from 'react';
import { Copy, Check, Code, FileCode } from 'lucide-react';
import { generateHtmlHeadCode, generateWebManifest } from '@/utils/file-helpers';

export function CodeSnippetGenerator() {
  const [activeTab, setActiveTab] = useState<'html' | 'manifest'>('html');
  const [copiedHtml, setCopiedHtml] = useState(false);
  const [copiedManifest, setCopiedManifest] = useState(false);

  const htmlCode = generateHtmlHeadCode();
  const manifestCode = generateWebManifest('My Web App', 'App');

  const copyToClipboard = (text: string, type: 'html' | 'manifest') => {
    navigator.clipboard.writeText(text);
    if (type === 'html') {
      setCopiedHtml(true);
      setTimeout(() => setCopiedHtml(false), 2000);
    } else {
      setCopiedManifest(true);
      setTimeout(() => setCopiedManifest(false), 2000);
    }
  };

  return (
    <div className="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 dark:border-slate-800 pb-4">
        <div>
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">
            HTML & Manifest Code Snippets
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Copy and paste this into your website&apos;s <code className="text-indigo-600 dark:text-indigo-400">&lt;head&gt;</code> tag
          </p>
        </div>

        {/* Tab switcher */}
        <div className="flex items-center space-x-2 bg-slate-100 dark:bg-slate-800 p-1 rounded-2xl">
          <button
            onClick={() => setActiveTab('html')}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              activeTab === 'html'
                ? 'bg-white dark:bg-slate-900 text-indigo-600 dark:text-indigo-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <Code className="w-3.5 h-3.5" />
            <span>HTML &lt;head&gt;</span>
          </button>
          <button
            onClick={() => setActiveTab('manifest')}
            className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              activeTab === 'manifest'
                ? 'bg-white dark:bg-slate-900 text-indigo-600 dark:text-indigo-400 shadow-sm'
                : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
            }`}
          >
            <FileCode className="w-3.5 h-3.5" />
            <span>site.webmanifest</span>
          </button>
        </div>
      </div>

      {/* Code Display Area */}
      <div className="relative rounded-2xl bg-slate-950 p-4 border border-slate-800 font-mono text-xs text-slate-200 overflow-x-auto">
        <button
          onClick={() =>
            copyToClipboard(
              activeTab === 'html' ? htmlCode : manifestCode,
              activeTab
            )
          }
          className="absolute top-3 right-3 flex items-center space-x-1 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-medium text-xs transition-colors shadow-sm"
        >
          {(activeTab === 'html' ? copiedHtml : copiedManifest) ? (
            <>
              <Check className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-emerald-400">Copied!</span>
            </>
          ) : (
            <>
              <Copy className="w-3.5 h-3.5" />
              <span>Copy</span>
            </>
          )}
        </button>

        <pre className="pr-16 leading-relaxed">
          <code>{activeTab === 'html' ? htmlCode : manifestCode}</code>
        </pre>
      </div>
    </div>
  );
}
