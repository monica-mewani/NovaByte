import React, { useEffect, useMemo, useState } from 'react';
import {
  Github, MessageCircle, Mail, Ticket, CheckCircle2,
  XCircle, Clock, ExternalLink, RefreshCw, Plug
} from 'lucide-react';
import { api } from '../services/api';
import toast from 'react-hot-toast';

interface Integration {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  status: 'connected' | 'disconnected' | 'pending';
  lastSync?: string;
  color: string;
}

const iconById: Record<string, React.ReactNode> = {
  github: <Github size={24} />,
  slack: <MessageCircle size={24} />,
  email: <Mail size={24} />,
  jira: <Ticket size={24} />,
};

const statusBadge = {
  connected: { label: 'Connected', icon: <CheckCircle2 size={14} />, classes: 'bg-green-500/10 text-green-500' },
  disconnected: { label: 'Disconnected', icon: <XCircle size={14} />, classes: 'bg-red-500/10 text-red-500' },
  pending: { label: 'Pending', icon: <Clock size={14} />, classes: 'bg-amber-500/10 text-amber-500' },
};

export const IntegrationsPage: React.FC = () => {
  const [integrations, setIntegrations] = useState<Integration[]>([]);
  const [loading, setLoading] = useState(true);

  const loadIntegrations = async () => {
    try {
      const data = await api.getIntegrations();
      setIntegrations(data.integrations.map((i) => ({ ...i, icon: iconById[i.id] || <Plug size={24} /> })));
    } catch (e) {
      console.error(e);
      toast.error('Failed to load integrations');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadIntegrations();
  }, []);

  const connectedCount = useMemo(() => integrations.filter(i => i.status === 'connected').length, [integrations]);
  const pendingCount = useMemo(() => integrations.filter(i => i.status === 'pending').length, [integrations]);
  const disconnectedCount = useMemo(() => integrations.filter(i => i.status === 'disconnected').length, [integrations]);

  const connect = async (id: string) => {
    try {
      await api.connectIntegration(id);
      toast.success('Integration connected');
      await loadIntegrations();
    } catch (e) {
      console.error(e);
    }
  };

  const syncAll = async () => {
    try {
      await api.syncIntegrations();
      toast.success('Integrations synced');
      await loadIntegrations();
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) {
    return <div className="p-8"><div className="skeleton h-56 w-full" /></div>;
  }

  return (
    <div className="p-6 md:p-8 max-w-5xl mx-auto animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-(--text-primary) flex items-center gap-2">
            <Plug size={24} className="text-primary-500" /> Integrations
          </h1>
          <p className="text-(--text-secondary) mt-1">Manage your onboarding tool connections</p>
        </div>
        <button onClick={syncAll} className="flex items-center gap-2 px-4 py-2 rounded-lg border border-(--border-default) text-sm font-medium text-(--text-secondary) hover:bg-(--bg-secondary) transition-colors">
          <RefreshCw size={16} /> Sync All
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        {[
          { label: 'Connected', value: connectedCount, color: 'text-green-500' },
          { label: 'Pending', value: pendingCount, color: 'text-amber-500' },
          { label: 'Disconnected', value: disconnectedCount, color: 'text-red-500' },
        ].map(s => (
          <div key={s.label} className="bg-(--bg-card) border border-(--border-default) rounded-xl p-5 text-center">
            <p className={`text-3xl font-bold ${s.color}`}>{s.value}</p>
            <p className="text-sm text-(--text-secondary) mt-1">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Integration Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {integrations.map((integration, i) => {
          const badge = statusBadge[integration.status];
          return (
            <div key={integration.id}
              className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6 hover:shadow-md transition-all animate-fade-in"
              style={{ animationDelay: `${i * 80}ms` }}
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className={`w-12 h-12 rounded-xl ${integration.color} text-white flex items-center justify-center`}>
                    {integration.icon}
                  </div>
                  <div>
                    <h3 className="font-semibold text-(--text-primary)">{integration.name}</h3>
                    <span className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full font-medium ${badge.classes}`}>
                      {badge.icon} {badge.label}
                    </span>
                  </div>
                </div>
              </div>
              <p className="text-sm text-(--text-secondary) mb-4">{integration.description}</p>
              <div className="flex items-center justify-between">
                {integration.lastSync && (
                  <span className="text-xs text-(--text-tertiary)">Last sync: {new Date(integration.lastSync).toLocaleString()}</span>
                )}
                <button onClick={() => connect(integration.id)} className={`flex items-center gap-1.5 text-sm font-medium px-3 py-1.5 rounded-lg transition-colors ${
                  integration.status === 'connected'
                    ? 'text-(--text-secondary) hover:bg-(--bg-secondary)'
                    : 'bg-primary-500 text-white hover:bg-primary-600'
                }`}>
                  {integration.status === 'connected' ? (
                    <>Connected <ExternalLink size={14} /></>
                  ) : (
                    <>Connect <ExternalLink size={14} /></>
                  )}
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
