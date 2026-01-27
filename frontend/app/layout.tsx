import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { AuthProvider } from '@/lib/auth-context';
import { I18nProvider } from '@/lib/i18n';
import LanguageSwitcher from '@/components/LanguageSwitcher';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Sentinel SSH Portal',
  description: 'Machine Reservation & SSH Access Management System',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <I18nProvider>
          <AuthProvider>
            <div className="min-h-screen">
              <header className="flex justify-end p-4">
                <LanguageSwitcher />
              </header>
              <main>{children}</main>
            </div>
          </AuthProvider>
        </I18nProvider>
      </body>
    </html>
  );
}
