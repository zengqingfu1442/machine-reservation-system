"use client";

import Link from 'next/link';
import { useAuth } from '@/lib/auth-context';
import { Shield, Server, Key, Users, ArrowRight, Terminal } from 'lucide-react';
import { useI18n } from '@/lib/i18n';

export default function Home() {
  const { user, loading } = useAuth();
  const { t } = useI18n();

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-primary-900 to-gray-900">
      {/* Header */}
      <header className="container mx-auto px-4 py-6">
        <nav className="flex justify-between items-center">
          <div className="flex items-center gap-2">
            <Shield className="w-8 h-8 text-primary-400" />
            <span className="text-xl font-bold text-white">Sentinel SSH Portal</span>
          </div>
          <div className="flex gap-4">
            {loading ? null : user ? (
              <Link
                href="/dashboard"
                className="btn-primary"
              >
                {t('nav.dashboard', 'Dashboard')}
              </Link>
            ) : (
              <>
                <Link
                  href="/auth/login"
                  className="px-4 py-2 text-gray-300 hover:text-white transition-colors"
                >
                  {t('nav.login', 'Sign In')}
                </Link>
                <Link
                  href="/auth/register"
                  className="btn-primary"
                >
                  {t('home.hero.start', 'Get Started')}
                </Link>
              </>
            )}
          </div>
        </nav>
      </header>

      {/* Hero Section */}
      <main className="container mx-auto px-4 py-20">
        <div className="text-center max-w-4xl mx-auto">
          <h1 className="text-5xl md:text-6xl font-bold text-white mb-6">
            {t('home.hero.title_pre', 'Secure Machine Access')}
            <span className="text-primary-400"> {t('home.hero.title_highlight', 'Made Simple')}</span>
          </h1>
          <p className="text-xl text-gray-300 mb-10 max-w-2xl mx-auto">
            {t('home.hero.subtitle', 'Centralized SSH key management and machine reservation system for DevOps teams. Manage access, audit connections, and secure your infrastructure.')}
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/auth/register"
              className="btn-primary text-lg px-8 py-3 flex items-center justify-center gap-2"
            >
              {t('home.hero.start', 'Start Free')} <ArrowRight className="w-5 h-5" />
            </Link>
            <Link
              href="#features"
              className="btn-secondary text-lg px-8 py-3"
            >
              {t('home.hero.learn_more', 'Learn More')}
            </Link>
          </div>
        </div>

        {/* Features Section */}
        <section id="features" className="mt-32 grid md:grid-cols-3 gap-8">
          <FeatureCard
            icon={<Key className="w-10 h-10" />}
            title={t('home.features.f1_title', 'SSH Key Management')}
            description={t('home.features.f1_desc', 'Upload and manage your SSH public keys. Automatically deploy keys to authorized machines.')}
          />
          <FeatureCard
            icon={<Server className="w-10 h-10" />}
            title={t('home.features.f2_title', 'Machine Reservation')}
            description={t('home.features.f2_desc', 'Request access to machines across departments. Get instant SSH access upon approval.')}
          />
          <FeatureCard
            icon={<Users className="w-10 h-10" />}
            title={t('home.features.f3_title', 'Role-Based Access')}
            description={t('home.features.f3_desc', 'Fine-grained sudo permissions. Control what users can do on each machine.')}
          />
        </section>

        {/* Stats Section */}
        <section className="mt-32 bg-white/5 rounded-2xl p-12">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <StatCard value="500+" label={t('home.stats.machines', 'Machines Managed')} />
            <StatCard value="1000+" label={t('home.stats.users', 'Active Users')} />
            <StatCard value="99.9%" label={t('home.stats.uptime', 'Uptime')} />
            <StatCard value="24/7" label={t('home.stats.support', 'Support')} />
          </div>
        </section>

        {/* How It Works */}
        <section className="mt-32">
          <h2 className="text-3xl font-bold text-white text-center mb-16">{t('home.how.title', 'How It Works')}</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <StepCard
              number="1"
              title={t('home.how.step1_title', 'Upload Your Key')}
              description={t('home.how.step1_desc', "Add your SSH public key to your profile. We'll handle the rest.")}
            />
            <StepCard
              number="2"
              title={t('home.how.step2_title', 'Request Access')}
              description={t('home.how.step2_desc', 'Browse available machines and request access. Admins will be notified.')}
            />
            <StepCard
              number="3"
              title={t('home.how.step3_title', 'Connect Securely')}
              description={t('home.how.step3_desc', 'Once approved, your key is deployed. SSH in with a single command.')}
            />
          </div>
        </section>

        {/* CTA Section */}
        <section className="mt-32 text-center">
          <div className="bg-primary-600/20 rounded-2xl p-12 border border-primary-500/30">
            <Terminal className="w-16 h-16 text-primary-400 mx-auto mb-6" />
            <h2 className="text-3xl font-bold text-white mb-4">{t('home.cta.title', 'Ready to secure your infrastructure?')}</h2>
            <p className="text-gray-300 mb-8 max-w-xl mx-auto">{t('home.cta.desc', 'Join thousands of DevOps teams who trust Sentinel SSH Portal for their access management needs.')}</p>
            <Link href="/auth/register" className="btn-primary text-lg px-8 py-3">{t('home.cta.button', 'Get Started Now')}</Link>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="container mx-auto px-4 py-12 mt-20 border-t border-gray-800">
        <div className="flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="flex items-center gap-2">
            <Shield className="w-6 h-6 text-primary-400" />
            <span className="text-gray-400">Sentinel SSH Portal</span>
          </div>
          <p className="text-gray-500 text-sm">&copy; {new Date().getFullYear()} {t('home.footer.copyright', 'DevOps Team. All rights reserved.')}</p>
        </div>
      </footer>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="bg-white/5 rounded-xl p-8 border border-gray-700 hover:border-primary-500 transition-colors">
      <div className="text-primary-400 mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-gray-400">{description}</p>
    </div>
  );
}

function StatCard({ value, label }: { value: string; label: string }) {
  return (
    <div>
      <div className="text-4xl font-bold text-primary-400 mb-2">{value}</div>
      <div className="text-gray-400">{label}</div>
    </div>
  );
}

function StepCard({ number, title, description }: { number: string; title: string; description: string }) {
  return (
    <div className="text-center">
      <div className="w-12 h-12 rounded-full bg-primary-600 text-white text-xl font-bold flex items-center justify-center mx-auto mb-4">{number}</div>
      <h3 className="text-xl font-semibold text-white mb-2">{title}</h3>
      <p className="text-gray-400">{description}</p>
    </div>
  );
}
