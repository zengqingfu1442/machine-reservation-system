'use client';

import { useEffect, useState } from 'react';
import { api, Assignment, User, Machine } from '@/lib/api';
import { Key, Plus, Search, Trash2, Loader2, X } from 'lucide-react';

export default function AdminAssignmentsPage() {
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);

  useEffect(() => {
    loadAssignments();
  }, []);

  const loadAssignments = async () => {
    try {
      const data = await api.getAssignments();
      setAssignments(data);
    } catch (error) {
      console.error('Failed to load assignments:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to revoke this assignment?')) return;
    try {
      await api.deleteAssignment(id);
      setAssignments(assignments.filter((a) => a.id !== id));
    } catch (error) {
      alert('Failed to delete assignment');
    }
  };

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
          <h1 className="text-2xl font-bold text-gray-900">Assignment Management</h1>
          <p className="text-gray-600 mt-1">Assign machines to users with permissions.</p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-5 h-5" />
          New Assignment
        </button>
      </div>

      {/* Assignments Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  User
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Machine
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Sudo Level
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Created
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {assignments.map((assignment) => (
                <tr key={assignment.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <span className="font-medium text-gray-900">
                      {assignment.user?.username || `User #${assignment.user_id}`}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <div>
                      <p className="font-medium text-gray-900">
                        {assignment.machine?.hostname || assignment.machine?.ip}
                      </p>
                      <p className="text-sm text-gray-500">{assignment.machine?.department}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${
                        assignment.sudo_level === 'full'
                          ? 'bg-green-100 text-green-700'
                          : assignment.sudo_level === 'restricted'
                          ? 'bg-yellow-100 text-yellow-700'
                          : 'bg-gray-100 text-gray-600'
                      }`}
                    >
                      {assignment.sudo_level.toUpperCase()}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${
                        assignment.is_active
                          ? 'bg-green-100 text-green-700'
                          : 'bg-gray-100 text-gray-600'
                      }`}
                    >
                      {assignment.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600">
                    {new Date(assignment.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 text-right">
                    <button
                      onClick={() => handleDelete(assignment.id)}
                      className="p-2 text-red-600 hover:bg-red-50 rounded-lg"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showAddModal && (
        <AddAssignmentModal
          onClose={() => setShowAddModal(false)}
          onAdded={(assignment) => {
            setAssignments([...assignments, assignment]);
            setShowAddModal(false);
          }}
        />
      )}
    </div>
  );
}

function AddAssignmentModal({
  onClose,
  onAdded,
}: {
  onClose: () => void;
  onAdded: (assignment: Assignment) => void;
}) {
  const [users, setUsers] = useState<User[]>([]);
  const [machines, setMachines] = useState<Machine[]>([]);
  const [formData, setFormData] = useState({
    user_id: 0,
    machine_id: 0,
    sudo_level: 'none' as 'none' | 'restricted' | 'full',
    restricted_commands: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [usersData, machinesData] = await Promise.all([
        api.getUsers(),
        api.getMachines(),
      ]);
      setUsers(usersData);
      setMachines(machinesData);
    } catch (error) {
      console.error('Failed to load data:', error);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const assignment = await api.createAssignment(formData);
      onAdded(assignment);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create assignment');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-lg w-full">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-semibold">Create Assignment</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm">{error}</div>
          )}

          <div>
            <label className="label">User *</label>
            <select
              value={formData.user_id}
              onChange={(e) =>
                setFormData({ ...formData, user_id: parseInt(e.target.value) })
              }
              className="input"
              required
            >
              <option value={0}>Select a user</option>
              {users.map((user) => (
                <option key={user.id} value={user.id}>
                  {user.username} ({user.email})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">Machine *</label>
            <select
              value={formData.machine_id}
              onChange={(e) =>
                setFormData({ ...formData, machine_id: parseInt(e.target.value) })
              }
              className="input"
              required
            >
              <option value={0}>Select a machine</option>
              {machines.map((machine) => (
                <option key={machine.id} value={machine.id}>
                  {machine.hostname || machine.ip} - {machine.department}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">Sudo Level *</label>
            <select
              value={formData.sudo_level}
              onChange={(e) =>
                setFormData({
                  ...formData,
                  sudo_level: e.target.value as 'none' | 'restricted' | 'full',
                })
              }
              className="input"
            >
              <option value="none">None</option>
              <option value="restricted">Restricted</option>
              <option value="full">Full</option>
            </select>
          </div>

          {formData.sudo_level === 'restricted' && (
            <div>
              <label className="label">Restricted Commands (JSON array)</label>
              <textarea
                value={formData.restricted_commands}
                onChange={(e) =>
                  setFormData({ ...formData, restricted_commands: e.target.value })
                }
                className="input min-h-[80px] font-mono text-sm"
                placeholder='["apt update", "apt install *"]'
              />
            </div>
          )}

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="btn-secondary flex-1">
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="btn-primary flex-1 flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Create Assignment'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
