'use client';

import { useEffect, useState } from 'react';
import { api, PublicKey } from '@/lib/api';
import { Key, Plus, Trash2, Copy, Check, X, Loader2 } from 'lucide-react';

export default function KeysPage() {
  const [keys, setKeys] = useState<PublicKey[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [copiedId, setCopiedId] = useState<number | null>(null);

  useEffect(() => {
    loadKeys();
  }, []);

  const loadKeys = async () => {
    try {
      const data = await api.getPublicKeys();
      setKeys(data);
    } catch (error) {
      console.error('Failed to load keys:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this key?')) return;
    try {
      await api.deletePublicKey(id);
      setKeys(keys.filter((k) => k.id !== id));
    } catch (error) {
      alert('Failed to delete key');
    }
  };

  const copyFingerprint = (fingerprint: string, id: number) => {
    navigator.clipboard.writeText(fingerprint);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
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
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">SSH Keys</h1>
          <p className="text-gray-600 mt-1">
            Manage your SSH public keys for machine access.
          </p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-5 h-5" />
          Add Key
        </button>
      </div>

      {keys.length === 0 ? (
        <div className="card text-center py-12">
          <Key className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No SSH Keys</h3>
          <p className="text-gray-500 mb-4">
            Add your SSH public key to enable secure access to machines.
          </p>
          <button
            onClick={() => setShowAddModal(true)}
            className="btn-primary inline-flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            Add Your First Key
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {keys.map((key) => (
            <div key={key.id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-4">
                  <div className="p-3 bg-primary-50 rounded-lg">
                    <Key className="w-6 h-6 text-primary-600" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{key.name}</h3>
                    <div className="flex items-center gap-2 mt-1">
                      <code className="text-sm bg-gray-100 px-2 py-1 rounded font-mono text-gray-600">
                        {key.fingerprint}
                      </code>
                      <button
                        onClick={() => copyFingerprint(key.fingerprint, key.id)}
                        className="p-1 hover:bg-gray-100 rounded"
                      >
                        {copiedId === key.id ? (
                          <Check className="w-4 h-4 text-green-600" />
                        ) : (
                          <Copy className="w-4 h-4 text-gray-400" />
                        )}
                      </button>
                    </div>
                    <p className="text-sm text-gray-500 mt-2">
                      Added on {new Date(key.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleDelete(key.id)}
                  className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              </div>
              <div className="mt-4 p-3 bg-gray-50 rounded-lg">
                <p className="text-xs text-gray-500 mb-1">Public Key</p>
                <code className="text-xs text-gray-600 break-all font-mono">
                  {key.key_content.length > 100
                    ? `${key.key_content.substring(0, 100)}...`
                    : key.key_content}
                </code>
              </div>
            </div>
          ))}
        </div>
      )}

      {showAddModal && (
        <AddKeyModal
          onClose={() => setShowAddModal(false)}
          onAdded={(newKey) => {
            setKeys([...keys, newKey]);
            setShowAddModal(false);
          }}
        />
      )}
    </div>
  );
}

function AddKeyModal({
  onClose,
  onAdded,
}: {
  onClose: () => void;
  onAdded: (key: PublicKey) => void;
}) {
  const [name, setName] = useState('');
  const [keyContent, setKeyContent] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const newKey = await api.addPublicKey(name, keyContent);
      onAdded(newKey);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add key');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl max-w-lg w-full">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-xl font-semibold">Add SSH Key</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {error && (
            <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm">
              {error}
            </div>
          )}

          <div>
            <label htmlFor="name" className="label">
              Key Name
            </label>
            <input
              id="name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="input"
              placeholder="e.g., My Laptop"
              required
            />
          </div>

          <div>
            <label htmlFor="key" className="label">
              Public Key
            </label>
            <textarea
              id="key"
              value={keyContent}
              onChange={(e) => setKeyContent(e.target.value)}
              className="input min-h-[120px] font-mono text-sm"
              placeholder="ssh-rsa AAAA... or ssh-ed25519 AAAA..."
              required
            />
            <p className="text-xs text-gray-500 mt-1">
              Paste your SSH public key (usually found in ~/.ssh/id_rsa.pub)
            </p>
          </div>

          <div className="flex gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="btn-secondary flex-1"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="btn-primary flex-1 flex items-center justify-center gap-2"
            >
              {loading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  <Plus className="w-5 h-5" />
                  Add Key
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
