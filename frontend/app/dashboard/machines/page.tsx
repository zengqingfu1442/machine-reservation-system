'use client';

import { useEffect, useState } from 'react';
import { useAuth } from '@/lib/auth-context';
import { api, Assignment } from '@/lib/api';
import { Server, Terminal, Copy, Check, Shield, AlertCircle } from 'lucide-react';

export default function MyMachinesPage() {
  const { user } = useAuth();
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [copiedId, setCopiedId] = useState<number | null>(null);

  useEffect(() => {
    loadAssignments();
  }, []);

  const loadAssignments = async () => {
    try {
      const data = await api.getMyMachines();
      setAssignments(data);
    } catch (error) {
      console.error('Failed to load assignments:', error);
    } finally {
      setLoading(false);
    }
  };

  const getSshCommand = (machine: Assignment['machine']) => {
    if (!machine) return '';
    const port = machine.ssh_port !== 22 ? ` -p ${machine.ssh_port}` : '';
    return `ssh ${user?.username}@${machine.ip}${port}`;
  };

  const copyToClipboard = (text: string, id: number) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const getSudoBadge = (level: string) => {
    switch (level) {
      case 'full':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-1 bg-green-100 text-green-700 text-xs rounded-full">
            <Shield className="w-3 h-3" />
            Full Sudo
          </span>
        );
      case 'restricted':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-1 bg-yellow-100 text-yellow-700 text-xs rounded-full">
            <AlertCircle className="w-3 h-3" />
            Restricted Sudo
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full">
            No Sudo
          </span>
        );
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
        <h1 className="text-2xl font-bold text-gray-900">My Machines</h1>
        <p className="text-gray-600 mt-1">
          Machines you have been granted access to.
        </p>
      </div>

      {assignments.length === 0 ? (
        <div className="card text-center py-12">
          <Server className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No Machines Assigned
          </h3>
          <p className="text-gray-500">
            Contact your administrator to request access to machines.
          </p>
        </div>
      ) : (
        <div className="grid gap-6">
          {assignments.map((assignment) => (
            <div key={assignment.id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-4">
                  <div
                    className={`p-3 rounded-lg ${
                      assignment.machine?.os_type === 'linux'
                        ? 'bg-orange-100'
                        : 'bg-blue-100'
                    }`}
                  >
                    <Terminal
                      className={`w-6 h-6 ${
                        assignment.machine?.os_type === 'linux'
                          ? 'text-orange-600'
                          : 'text-blue-600'
                      }`}
                    />
                  </div>
                  <div>
                    <div className="flex items-center gap-3">
                      <h3 className="font-semibold text-gray-900">
                        {assignment.machine?.hostname || assignment.machine?.ip}
                      </h3>
                      {getSudoBadge(assignment.sudo_level)}
                    </div>
                    <p className="text-sm text-gray-500 mt-1">
                      {assignment.machine?.ip} • {assignment.machine?.department} •{' '}
                      {assignment.machine?.os_type?.toUpperCase()}
                    </p>
                    {assignment.machine?.description && (
                      <p className="text-sm text-gray-600 mt-2">
                        {assignment.machine.description}
                      </p>
                    )}
                  </div>
                </div>
                <div
                  className={`px-2 py-1 rounded text-xs font-medium ${
                    assignment.machine?.status === 'active'
                      ? 'bg-green-100 text-green-700'
                      : assignment.machine?.status === 'maintenance'
                      ? 'bg-yellow-100 text-yellow-700'
                      : 'bg-gray-100 text-gray-600'
                  }`}
                >
                  {assignment.machine?.status?.toUpperCase()}
                </div>
              </div>

              <div className="mt-4 flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                <span className="text-sm text-gray-500">SSH Command:</span>
                <code className="flex-1 text-sm font-mono bg-gray-100 px-3 py-1 rounded">
                  {getSshCommand(assignment.machine)}
                </code>
                <button
                  onClick={() =>
                    copyToClipboard(getSshCommand(assignment.machine), assignment.id)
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

              {assignment.sudo_level === 'restricted' &&
                assignment.restricted_commands && (
                  <div className="mt-3 p-3 bg-yellow-50 rounded-lg">
                    <p className="text-xs text-yellow-700 font-medium mb-1">
                      Allowed Sudo Commands:
                    </p>
                    <code className="text-xs text-yellow-600 font-mono">
                      {assignment.restricted_commands}
                    </code>
                  </div>
                )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
