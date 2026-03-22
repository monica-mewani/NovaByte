import React, { useEffect, useMemo, useState } from 'react';
import {
  BarChart3, TrendingUp, Clock, Users, AlertTriangle,
  CheckCircle2, ArrowUp, ArrowDown
} from 'lucide-react';
import { api } from '../services/api';

export const AnalyticsPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<{
    averageOnboardingTime: number;
    completionRate: number;
    activeOnboardings: number;
    blockedTasks: number;
    weeklyCompletions: number[];
    departmentBreakdown: Record<string, number>;
    insights: Array<{ label: string; value: string; trend: string }>;
    phaseBreakdown: Array<{ phase: string; avg: string; pct: number }>;
  } | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getAnalytics();
        setAnalytics(data);
      } catch (e) {
        console.error(e);
      }
    };
    load();
  }, []);

  const weeklyData = analytics?.weeklyCompletions?.length ? analytics.weeklyCompletions : [0, 0, 0, 0, 0, 0, 0];
  const maxVal = Math.max(...weeklyData);

  const departmentData = useMemo(() => {
    const entries = Object.entries(analytics?.departmentBreakdown || {});
    const palette = ['bg-blue-500', 'bg-purple-500', 'bg-green-500', 'bg-amber-500', 'bg-cyan-500', 'bg-orange-500'];
    return entries.map(([name, value], i) => ({ name, value, color: palette[i % palette.length] }));
  }, [analytics]);
  const deptMax = Math.max(...departmentData.map(d => d.value));

  if (!analytics) {
    return <div className="p-8"><div className="skeleton h-56 w-full" /></div>;
  }

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-(--text-primary) flex items-center gap-2">
          <BarChart3 size={24} className="text-primary-500" /> Analytics
        </h1>
        <p className="text-(--text-secondary) mt-1">Onboarding metrics and productivity insights</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Avg. Onboarding Time', value: `${analytics.averageOnboardingTime} days`, change: '-12%', up: false, icon: <Clock size={20} />, color: 'from-blue-500 to-blue-600' },
          { label: 'Completion Rate', value: `${Math.round(analytics.completionRate)}%`, change: '+5%', up: true, icon: <CheckCircle2 size={20} />, color: 'from-green-500 to-emerald-600' },
          { label: 'Active Onboardings', value: String(analytics.activeOnboardings), change: '+3', up: true, icon: <Users size={20} />, color: 'from-purple-500 to-purple-600' },
          { label: 'Blocked Tasks', value: String(analytics.blockedTasks), change: '-2', up: false, icon: <AlertTriangle size={20} />, color: 'from-red-500 to-red-600' },
        ].map(kpi => (
          <div key={kpi.label} className="bg-(--bg-card) border border-(--border-default) rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <div className={`p-2.5 rounded-lg bg-linear-to-br ${kpi.color} text-white`}>{kpi.icon}</div>
              <span className={`flex items-center gap-0.5 text-xs font-medium ${
                (kpi.label === 'Blocked Tasks' ? !kpi.up : kpi.up) ? 'text-green-500' : 'text-red-500'
              }`}>
                {kpi.up ? <ArrowUp size={12} /> : <ArrowDown size={12} />} {kpi.change}
              </span>
            </div>
            <p className="text-2xl font-bold text-(--text-primary)">{kpi.value}</p>
            <p className="text-sm text-(--text-secondary) mt-0.5">{kpi.label}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Weekly Completions Chart */}
        <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-semibold text-(--text-primary)">Weekly Completions</h3>
            <span className="text-xs text-(--text-tertiary)">Last 7 weeks</span>
          </div>
          <div className="flex items-end gap-3 h-48">
            {weeklyData.map((val, i) => (
              <div key={i} className="flex-1 flex flex-col items-center gap-2">
                <span className="text-xs text-(--text-tertiary)">{val}%</span>
                <div className="w-full bg-(--bg-tertiary) rounded-t-lg overflow-hidden" style={{ height: '100%' }}>
                  <div
                    className="w-full bg-gradient-to-t from-primary-600 to-primary-400 rounded-t-lg transition-all duration-700"
                    style={{ height: `${maxVal ? (val / maxVal) * 100 : 0}%`, marginTop: `${maxVal ? 100 - (val / maxVal) * 100 : 100}%` }}
                  />
                </div>
                <span className="text-[10px] text-(--text-tertiary)">W{i + 1}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Department Breakdown */}
        <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-semibold text-(--text-primary)">Department Distribution</h3>
            <span className="text-xs text-(--text-tertiary)">By team size</span>
          </div>
          <div className="space-y-4">
            {departmentData.map(dept => (
              <div key={dept.name}>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-sm font-medium text-(--text-primary)">{dept.name}</span>
                  <span className="text-sm text-(--text-secondary)">{dept.value} engineers</span>
                </div>
                <div className="h-2.5 bg-(--bg-tertiary) rounded-full overflow-hidden">
                  <div className={`h-full ${dept.color} rounded-full transition-all duration-700`}
                    style={{ width: `${deptMax ? (dept.value / deptMax) * 100 : 0}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Productivity Insights */}
        <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6">
          <h3 className="font-semibold text-(--text-primary) mb-4">Productivity Insights</h3>
          <div className="space-y-4">
            {(analytics.insights || []).map(insight => (
              <div key={insight.label} className="flex items-center justify-between p-3 rounded-lg hover:bg-(--bg-secondary) transition-colors">
                <span className="text-sm text-(--text-secondary)">{insight.label}</span>
                <div className="flex items-center gap-3">
                  <span className="text-sm font-bold text-(--text-primary)">{insight.value}</span>
                  <span className="text-xs text-green-500 font-medium">{insight.trend}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Onboarding Timeline Stats */}
        <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6">
          <h3 className="font-semibold text-(--text-primary) mb-4">Onboarding Phases Breakdown</h3>
          <div className="space-y-3">
            {(analytics.phaseBreakdown || []).map(p => (
              <div key={p.phase} className="flex items-center gap-4">
                <span className="text-sm text-(--text-secondary) w-40 shrink-0">{p.phase}</span>
                <div className="flex-1 h-2 bg-(--bg-tertiary) rounded-full overflow-hidden">
                  <div className="h-full bg-linear-to-r from-primary-500 to-accent-500 rounded-full" style={{ width: `${p.pct}%` }} />
                </div>
                <span className="text-xs text-(--text-tertiary) w-16 text-right">{p.avg}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
