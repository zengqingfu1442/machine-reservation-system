'use client';

import { useEffect, useState } from 'react';
import { api, Machine } from '@/lib/api';
import { Server, Plus, Search, Edit, Trash2, Upload, Loader2, X } from 'lucide-react';

export default function AdminMachinesPage() {
  const [machines, setMachines] = useState<Machine[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingMachine, setEditingMachine] = useState<Machine | null>(null);
  const [showImportModal, setShowImportModal] = useState(false);

  useEffect(() => {
    loadMachines();
  }, []);

  const loadMachines = async () => {
    try {
      const data = await api.getMachines();
      setMachines(data);
    } catch (error) {
      console.error('Failed to load machines:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this machine?')) return;
    try {
      await api.deleteMachine(id);
      setMachines(machines.filter((m) => m.id !== id));
    } catch (error) {
      alert('Failed to delete machine');
    }
  };

  const filteredMachines = machines.filter(
    (machine) =>
      machine.ip.toLowerCase().includes(searchTerm.toLowerCase()) ||
      machine.hostname?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      machine.department.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-12 h-12 animate-spin text-primary-600" />
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Machine Management</h1>
          <p className="text-gray-600 mt-1">Manage servers and machines.</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={() => setShowImportModal(true)}
            className="btn-secondary flex items-center gap-2"
          >
            <Upload className="w-5 h-5" />
            Import
          </button>
          <button
            onClick={() => setShowAddModal(true)}
            className="btn-primary flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            Add Machine
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="card mb-6">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search machines..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="input pl-10"
          />
        </div>
      </div>

      {/* Machines Grid */}
      <div className="grid gap-6">
        {filteredMachines.map((machine) => (
          <div key={machine.id} className="card">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-4">
                <div
                  className={`p-3 rounded-lg ${
                    machine.os_type === 'linux' ? 'bg-orange-100' : 'bg-blue-100'
                  }`}
                >
                  <Server
                    className={`w-6 h-6 ${
                      machine.os_type === 'linux' ? 'text-orange-600' : 'text-blue-600'
                    }`}
                  />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">
                    {machine.hostname || machine.ip}
                  </h3>
                  <p className="text-sm text-gray-500 mt-1">
                    {machine.ip} • Port {machine.ssh_port} • {machine.department} •{' '}
                    {machine.os_type.toUpperCase()}
                  </p>
                  {machine.description && (
                    <p className="text-sm text-gray-600 mt-2">{machine.description}</p>
                  )}
                </div>
              </div>
                <div className="flex items-center gap-2">
                <span
                  className={`px-2 py-1 rounded text-xs font-medium ${
                    machine.status === 'active'
                      ? 'bg-green-100 text-green-700'
                      : machine.status === 'maintenance'
                      ? 'bg-yellow-100 text-yellow-700'
                      : 'bg-gray-100 text-gray-600'
                  }`}
                >
                  {machine.status.toUpperCase()}
                </span>
                <button
                  onClick={() => {
                    setEditingMachine(machine);
                    setShowAddModal(true);
                  }}
                  className="p-2 text-gray-700 hover:bg-gray-50 rounded-lg"
                >
                  <Edit className="w-4 h-4" />
                </button>
                <button
                  onClick={() => handleDelete(machine.id)}
                  className="p-2 text-red-600 hover:bg-red-50 rounded-lg"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {showAddModal && (
        <AddMachineModal
          initial={editingMachine}
          onClose={() => {
            setShowAddModal(false);
            setEditingMachine(null);
          }}
          onSaved={(machine) => {
            if (editingMachine) {
              // update
              setMachines(machines.map((m) => (m.id === machine.id ? machine : m)));
            } else {
              setMachines([...machines, machine]);
            }
            setShowAddModal(false);
            setEditingMachine(null);
          }}
        />
      )}

      {showImportModal && (
        <ImportModal
          onClose={() => setShowImportModal(false)}
          onImported={() => {
            loadMachines();
            setShowImportModal(false);
          }}
        />
      )}
    </div>
  );
}

function AddMachineModal({
  initial,
  onClose,
  onSaved,
}: {
  initial?: Machine | null;
  onClose: () => void;
  onSaved: (machine: Machine) => void;
}) {
  const [formData, setFormData] = useState(() => ({
    ip: initial?.ip || '',
    hostname: initial?.hostname || '',
    department: initial?.department || '',
    os_type: (initial?.os_type as 'linux' | 'windows') || 'linux',
    ssh_port: initial?.ssh_port || 22,
    description: initial?.description || '',
    admin_username: initial?.admin_username || '',
    admin_auth_method: initial?.admin_username ? 'password' : 'password',
    admin_password: '',
    admin_private_key: '',
  }));
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Validation: if admin_username provided, require one auth method value
      if (formData.admin_username) {
        if (formData.admin_auth_method === 'password' && !formData.admin_password) {
          throw new Error('Please provide the admin password');
        }
        if (formData.admin_auth_method === 'private_key' && !formData.admin_private_key) {
          throw new Error('Please provide the admin private key');
        }
      }

      let payload: any = { ...formData };
      // Only send the chosen auth value
      if (payload.admin_auth_method === 'password') {
        delete payload.admin_private_key;
      } else if (payload.admin_auth_method === 'private_key') {
        delete payload.admin_password;
      }
      delete payload.admin_auth_method;

      // Clean up empty fields
      if (!payload.admin_password) delete payload.admin_password;
      if (!payload.admin_private_key) delete payload.admin_private_key;

      let machine;
      if (initial) {
        machine = await api.updateMachine((initial as Machine).id, payload);
      } else {
        machine = await api.createMachine(payload);
      }
      onSaved(machine);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add machine');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-lg w-full max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-semibold">Add Machine</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm">{error}</div>
          )}

          <div>
            <label className="label">IP Address *</label>
            <input
              type="text"
              value={formData.ip}
              onChange={(e) => setFormData({ ...formData, ip: e.target.value })}
              className="input"
              required
            />
          </div>

          <div>
            <label className="label">Hostname</label>
            <input
              type="text"
              value={formData.hostname}
              onChange={(e) => setFormData({ ...formData, hostname: e.target.value })}
              className="input"
            />
          </div>

          <div>
            <label className="label">Department *</label>
            <input
              type="text"
              value={formData.department}
              onChange={(e) => setFormData({ ...formData, department: e.target.value })}
              className="input"
              required
            />
          </div>

          <div>
            <label className="label">OS Type *</label>
            <select
              value={formData.os_type}
              onChange={(e) =>
                setFormData({ ...formData, os_type: e.target.value as 'linux' | 'windows' })
              }
              className="input"
            >
              <option value="linux">Linux</option>
              <option value="windows">Windows</option>
            </select>
          </div>

          <div>
            <label className="label">SSH Port</label>
            <input
              type="number"
              value={formData.ssh_port}
              onChange={(e) =>
                setFormData({ ...formData, ssh_port: parseInt(e.target.value) })
              }
              className="input"
              min="1"
              max="65535"
            />
          </div>

          <div>
            <label className="label">Admin Username (for machine)</label>
            <input
              type="text"
              value={formData.admin_username}
              onChange={(e) => setFormData({ ...formData, admin_username: e.target.value })}
              className="input"
              placeholder="e.g. root or administrator"
            />
          </div>

          <div>
            <label className="label">Auth Method</label>
            <div className="flex items-center gap-4">
              <label className="inline-flex items-center gap-2">
                <input
                  type="radio"
                  name="auth_method"
                  checked={formData.admin_auth_method === 'password'}
                  onChange={() => setFormData({ ...formData, admin_auth_method: 'password' })}
                />
                Password
              </label>
              <label className="inline-flex items-center gap-2">
                <input
                  type="radio"
                  name="auth_method"
                  checked={formData.admin_auth_method === 'private_key'}
                  onChange={() => setFormData({ ...formData, admin_auth_method: 'private_key' })}
                />
                Private Key
              </label>
            </div>
          </div>

          {formData.admin_auth_method === 'password' ? (
            <div>
              <label className="label">Admin Password</label>
              <input
                type="password"
                value={formData.admin_password}
                onChange={(e) => setFormData({ ...formData, admin_password: e.target.value })}
                className="input"
              />
            </div>
          ) : (
            <div>
              <label className="label">Admin Private Key</label>
              <textarea
                value={formData.admin_private_key}
                onChange={(e) => setFormData({ ...formData, admin_private_key: e.target.value })}
                className="input min-h-[120px]"
              />
            </div>
          )}

          <div>
            <label className="label">Description</label>
            <textarea
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              className="input min-h-[80px]"
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="btn-secondary flex-1">
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="btn-primary flex-1 flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Add Machine'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function ImportModal({ onClose, onImported }: { onClose: () => void; onImported: () => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;

    setLoading(true);
    try {
      const importResult = await api.bulkImportMachines(file);
      setResult(importResult);
      if (importResult.success > 0) {
        setTimeout(() => onImported(), 2000);
      }
    } catch (error) {
      alert('Import failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-lg w-full">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-semibold">Import Machines</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="label">Excel File (.xlsx)</label>
            <input
              type="file"
              accept=".xlsx,.xls"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="input"
              required
            />
            <p className="text-xs text-gray-500 mt-1">
              Expected columns: IP, Hostname, Subnet, Department, OS Type, SSH Port, Description
            </p>
          </div>

          {result && (
            <div className="bg-blue-50 p-4 rounded-lg">
              <p className="text-sm font-medium text-blue-900">Import Results:</p>
              <ul className="text-sm text-blue-700 mt-2 space-y-1">
                <li>Total: {result.total}</li>
                <li>Success: {result.success}</li>
                <li>Failed: {result.failed}</li>
              </ul>
              {result.errors.length > 0 && (
                <div className="mt-2">
                  <p className="text-xs text-red-600">Errors:</p>
                  <ul className="text-xs text-red-600 mt-1">
                    {result.errors.slice(0, 5).map((err: string, i: number) => (
                      <li key={i}>{err}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="btn-secondary flex-1">
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || !file}
              className="btn-primary flex-1 flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Import'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
