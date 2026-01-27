"use client";

import { useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { api } from '@/lib/api';
import { useAuth } from '@/lib/auth-context';
import { Loader2 } from 'lucide-react';

export default function FeishuCallbackClient() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const { refreshUser } = useAuth();
  const [error, setError] = useState('');

  useEffect(() => {
    const code = searchParams.get('code');
    if (code) {
      handleCallback(code);
    } else {
      setError('No authorization code received');
    }
  }, [searchParams]);

  const handleCallback = async (code: string) => {
    try {
      await api.feishuCallback(code);
      await refreshUser();
      router.push('/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-primary-900 to-gray-900 flex items-center justify-center px-4">
      <div className="text-center">
        {error ? (
          <div className="card max-w-md">
            <h1 className="text-xl font-bold text-red-600 mb-4">Authentication Failed</h1>
            <p className="text-gray-600 mb-4">{error}</p>
            <a href="/auth/login" className="btn-primary">
              Back to Login
            </a>
          </div>
        ) : (
          <div className="text-white">
            <Loader2 className="w-12 h-12 animate-spin mx-auto mb-4" />
            <p>Completing authentication...</p>
          </div>
        )}
      </div>
    </div>
  );
}
