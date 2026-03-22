import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Users, Search, Filter, TrendingUp, Clock, CheckCircle2,
  ArrowRight
} from 'lucide-react';
import { api } from '../services/api';
import type { OnboardingSession } from '../types';

export const AdminDashboardPage: React.FC = () => {
  const [sessions, setSessions] = useState<OnboardingSession[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');
  const navigate = useNavigate();

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getSessions();
        setSessions(data);
      } catch (e) { console.error(e); }
      finally { setIsLoading(false); }
    };
    load();
  }, []);

  const completedCount = sessions.filter(s => s.status === 'Completed').length;
  const inProgressCount = sessions.filter(s => s.status === 'In Progress').length;
  const completionRate = sessions.length > 0 ? Math.round((completedCount / sessions.length) * 100) : 0;

  const filtered = sessions.filter(s => {
    if (statusFilter !== 'All' && s.status !== statusFilter) return false;
    if (search) {
      const q = search.toLowerCase();
      return s.employee_email.toLowerCase().includes(q) || s.session_id.toLowerCase().includes(q);
    }
    return true;
  });

  if (isLoading) {
    return (
      <div className="p-8 space-y-4">
        <div className="grid grid-cols-4 gap-4">{[1,2,3,4].map(i => <div key={i} className="skeleton h-28" />)}</div>
        <div className="skeleton h-96" />
      </div>
    );
  }

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto animate-fade-in">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-(--text-primary) flex items-center gap-2">
            <Users size={24} className="text-primary-500" /> HR Admin Dashboard
          </h1>
          <p className="text-(--text-secondary) mt-1">Monitor and manage developer onboarding</p>
        </div>
        <button onClick={() => navigate('/app/profile')}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary-500 text-white text-sm font-medium hover:bg-primary-600 transition-colors">
          + New Onboarding
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total Sessions', value: sessions.length, icon: <Users size={20} />, color: 'from-blue-500 to-blue-600' },
          { label: 'In Progress', value: inProgressCount, icon: <Clock size={20} />, color: 'from-amber-500 to-orange-500' },
          { label: 'Completed', value: completedCount, icon: <CheckCircle2 size={20} />, color: 'from-green-500 to-emerald-600' },
          { label: 'Completion Rate', value: `${completionRate}%`, icon: <TrendingUp size={20} />, color: 'from-purple-500 to-purple-600' },
        ].map(stat => (
          <div key={stat.label} className="bg-(--bg-card) border border-(--border-default) rounded-xl p-5">
            <div className={`inline-flex p-2.5 rounded-lg bg-linear-to-br ${stat.color} text-white mb-3`}>{stat.icon}</div>
            <p className="text-2xl font-bold text-(--text-primary)">{stat.value}</p>
            <p className="text-sm text-(--text-secondary)">{stat.label}</p>
          </div>
        ))}
      </div>

      {/* Filters + Table */}
      <div className="bg-(--bg-card) border border-(--border-default) rounded-xl overflow-hidden">
        <div className="p-4 border-b border-(--border-default) flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
            <input type="text" value={search} onChange={e => setSearch(e.target.value)} placeholder="Search employees..."
              className="w-full pl-9 pr-4 py-2 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-sm text-(--text-primary) focus:outline-none focus:ring-2 focus:ring-primary-500" />
          </div>
          <div className="relative">
            <Filter size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}
              className="pl-9 pr-8 py-2 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-sm text-(--text-primary) appearance-none focus:outline-none focus:ring-2 focus:ring-primary-500">
              <option value="All">All Statuses</option>
              <option value="In Progress">In Progress</option>
              <option value="Completed">Completed</option>
            </select>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full">
            <thead>
              <tr className="border-b border-(--border-default)">
                {['Employee', 'Persona', 'Phase', 'Status', 'Started', 'Action'].map(h => (
                  <th key={h} className="px-6 py-3 text-left text-xs font-semibold text-(--text-tertiary) uppercase tracking-wider">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered.map(session => (
                <tr key={session.session_id} className="border-b border-(--border-subtle) hover:bg-(--bg-secondary) transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-linear-to-br from-primary-400 to-accent-400 flex items-center justify-center text-white text-sm font-bold">
                        {session.employee_email.charAt(0).toUpperCase()}
                      </div>
                      <div>
                        <p className="text-sm font-medium text-(--text-primary)">{session.employee_email.split('@')[0]}</p>
                        <p className="text-xs text-(--text-tertiary)">{session.employee_email}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 text-sm text-(--text-secondary)">{session.persona_match}</td>
                  <td className="px-6 py-4 text-sm text-(--text-secondary)">{session.current_phase}</td>
                  <td className="px-6 py-4">
                    <span className={`text-xs px-2.5 py-1 rounded-full font-medium ${
                      session.status === 'Completed' ? 'bg-green-500/10 text-green-500' : 'bg-blue-500/10 text-blue-500'
                    }`}>
                      {session.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-sm text-(--text-secondary)">
                    {new Date(session.started_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4">
                    <button onClick={() => navigate(`/app/chat`)}
                      className="flex items-center gap-1 text-sm text-primary-500 hover:text-primary-400 font-medium">
                      View Chat <ArrowRight size={14} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {filtered.length === 0 && (
          <div className="text-center py-16">
            <Users size={48} className="text-(--text-tertiary) mx-auto mb-3" />
            <p className="text-(--text-primary) font-medium">No sessions found</p>
          </div>
        )}
      </div>
    </div>
  );
};
