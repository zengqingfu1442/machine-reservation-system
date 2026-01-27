'use client';

import { useEffect, useState } from 'react';
import { api, User, Machine, Assignment } from '@/lib/api';
import { Users, Server, Key, Activity } from 'lucide-react';
import Link from 'next/link';

export default function AdminPage() {
  const [stats, setStats] = useState({
    users: 0,
    machines: 0,
    assignments: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const [users, machines, assignments] = await Promise.all([
        api.getUsers(),
        api.getMachines(),
        api.getAssignments(),
      ]);
      setStats({
        users: users.length,
        machines: machines.length,
        assignments: assignments.length,
      });
    } catch (error) {
      console.error('Failed to load stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-gray-600 mt-1">
          Manage users, machines, and access assignments.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <StatsCard
          icon={<Users className="w-6 h-6" />}
          label="Total Users"
          value={stats.users}
          link="/admin/users"
          color="blue"
        />
        <StatsCard
          icon={<Server className="w-6 h-6" />}
          label="Total Machines"
          value={stats.machines}
          link="/admin/machines"
          color="green"
        />
        <StatsCard
          icon={<Key className="w-6 h-6" />}
          label="Active Assignments"
          value={stats.assignments}
          link="/admin/assignments"
          color="purple"
        />
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <ActionCard
            title="Manage Users"
            description="View, edit, and manage user accounts"
            link="/admin/users"
            icon={<Users className="w-5 h-5" />}
          />
          <ActionCard
            title="Manage Machines"
            description="Add, edit, and configure machines"
            link="/admin/machines"
            icon={<Server className="w-5 h-5" />}
          />
          <ActionCard
            title="Manage Assignments"
            description="Assign machines to users with permissions"
            link="/admin/assignments"
            icon={<Key className="w-5 h-5" />}
          />
          <ActionCard
            title="System Activity"
            description="View system logs and activity"
            link="/admin"
            icon={<Activity className="w-5 h-5" />}
          />
        </div>
      </div>
    </div>
  );
}

function StatsCard({
  icon,
  label,
  value,
  link,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  link: string;
  color: 'blue' | 'green' | 'purple';
}) {
  const colors = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
  };

  return (
    <Link href={link} className="card hover:shadow-md transition-shadow">
      <div className="flex items-center gap-4">
        <div className={`p-3 rounded-lg ${colors[color]}`}>{icon}</div>
        <div>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          <p className="text-sm text-gray-500">{label}</p>
        </div>
      </div>
    </Link>
  );
}

function ActionCard({
  title,
  description,
  link,
  icon,
}: {
  title: string;
  description: string;
  link: string;
  icon: React.ReactNode;
}) {
  return (
    <Link
      href={link}
      className="p-4 border border-gray-200 rounded-lg hover:border-primary-300 hover:bg-primary-50 transition-colors"
    >
      <div className="flex items-start gap-3">
        <div className="p-2 bg-primary-100 text-primary-600 rounded-lg">{icon}</div>
        <div>
          <h3 className="font-medium text-gray-900">{title}</h3>
          <p className="text-sm text-gray-500 mt-1">{description}</p>
        </div>
      </div>
    </Link>
  );
}
