"use client";

import React from 'react';
import { useI18n } from '@/lib/i18n';

export default function LanguageSwitcher() {
  const { locale, setLocale } = useI18n();

  return (
    <div className="ml-4">
      <select
        aria-label="Language"
        value={locale}
        onChange={(e) => setLocale(e.target.value as 'en' | 'zh')}
        className="px-3 py-1 rounded border border-blue-500 bg-white text-gray-800 shadow-sm hover:bg-blue-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
      >
        <option value="en">EN</option>
        <option value="zh">中文</option>
      </select>
    </div>
  );
}
