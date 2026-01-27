'use client';

import { useEffect, useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api, Assignment, PublicKey } from '@/lib/api';
import { Server, Key, Terminal, Copy, Check } from 'lucide-react';

export default function DashboardPage() {
  const { user } = useAuth();
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [keys, setKeys] = useState<PublicKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [copiedId, setCopiedId] = useState<number | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [assignmentsData, keysData] = await Promise.all([
        api.getMyMachines(),
        api.getPublicKeys(),
      ]);
      setAssignments(assignmentsData);
      setKeys(keysData);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text: string, id: number) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const getSshCommand = (machine: Assignment['machine']) => {
    if (!machine) return '';
    const port = machine.ssh_port !== 22 ? ` -p ${machine.ssh_port}` : '';
    return `ssh ${user?.username}@${machine.ip}${port}`;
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
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.username}!
        </h1>
        <p className="text-gray-600 mt-1">
          Here&apos;s an overview of your SSH access.
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <StatsCard
          icon={<Server className="w-6 h-6" />}
          label="Assigned Machines"
          value={assignments.length}
          color="blue"
        />
        <StatsCard
          icon={<Key className="w-6 h-6" />}
          label="SSH Keys"
          value={keys.length}
          color="green"
        />
        <StatsCard
          icon={<Terminal className="w-6 h-6" />}
          label="Active Sessions"
          value={0}
          color="purple"
        />
      </div>

      {/* Quick Access */}
      <div className="card mb-8">
        <h2 className="text-lg font-semibold mb-4">Quick SSH Access</h2>
        {assignments.length === 0 ? (
          <p className="text-gray-500">
            No machines assigned yet. Contact your administrator to request access.
          </p>
        ) : (
          <div className="space-y-3">
            {assignments.slice(0, 5).map((assignment) => (
              <div
                key={assignment.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div className="flex items-center gap-3">
                  <div
                    className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                      assignment.machine?.os_type === 'linux'
                        ? 'bg-orange-100 text-orange-600'
                        : 'bg-blue-100 text-blue-600'
                    }`}
                  >
                    <Terminal className="w-5 h-5" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">
                      {assignment.machine?.hostname || assignment.machine?.ip}
                    </p>
                    <p className="text-sm text-gray-500">
                      {assignment.machine?.department} •{' '}
                      {assignment.machine?.os_type?.toUpperCase()}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <code className="text-sm bg-gray-100 px-3 py-1 rounded font-mono">
                    {getSshCommand(assignment.machine)}
                  </code>
                  <button
                    onClick={() =>
                      copyToClipboard(
                        getSshCommand(assignment.machine),
                        assignment.id
                      )
                    }
                    className="p-2 hover:bg-gray-200 rounded transition-colors"
                  >
                    {copiedId === assignment.id ? (
                      <Check className="w-4 h-4 text-green-600" />
                    ) : (
                      <Copy className="w-4 h-4 text-gray-500" />
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* SSH Keys Summary */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Your SSH Keys</h2>
        {keys.length === 0 ? (
          <p className="text-gray-500">
            No SSH keys added yet. Add your public key to enable SSH access.
          </p>
        ) : (
          <div className="space-y-2">
            {keys.map((key) => (
              <div
                key={key.id}
                className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
              >
                <div className="flex items-center gap-3">
                  <Key className="w-5 h-5 text-gray-400" />
                  <div>
                    <p className="font-medium text-gray-900">{key.name}</p>
                    <p className="text-sm text-gray-500 font-mono">
                      {key.fingerprint}
                    </p>
                  </div>
                </div>
                <span className="text-sm text-gray-500">
                  Added {new Date(key.created_at).toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function StatsCard({
  icon,
  label,
  value,
  color,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
  color: 'blue' | 'green' | 'purple';
}) {
  const colors = {
    blue: 'bg-blue-50 text-blue-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
  };

  return (
    <div className="card">
      <div className="flex items-center gap-4">
        <div className={`p-3 rounded-lg ${colors[color]}`}>{icon}</div>
        <div>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          <p className="text-sm text-gray-500">{label}</p>
        </div>
      </div>
    </div>
  );
}
