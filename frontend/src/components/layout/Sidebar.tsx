import React, { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, MessageSquare, ClipboardCheck, User, BookOpen,
  Users, Activity, Plug, BarChart3, ChevronLeft, ChevronRight,
  Sparkles, Zap, Map
} from 'lucide-react';

interface NavItem {
  label: string;
  path: string;
  icon: React.ReactNode;
  badge?: number;
}

const mainNav: NavItem[] = [
  { label: 'Dashboard', path: '/app/dashboard', icon: <LayoutDashboard size={20} /> },
  { label: 'AI Chat', path: '/app/chat', icon: <MessageSquare size={20} /> },
  { label: 'Checklist', path: '/app/checklist', icon: <ClipboardCheck size={20} /> },
  { label: 'Profile', path: '/app/profile', icon: <User size={20} /> },
  { label: 'Roadmap', path: '/app/roadmap', icon: <Map size={20} /> },
];

const resourceNav: NavItem[] = [
  { label: 'Knowledge Base', path: '/app/knowledge', icon: <BookOpen size={20} /> },
  { label: 'Timeline', path: '/app/timeline', icon: <Activity size={20} /> },
  { label: 'Integrations', path: '/app/integrations', icon: <Plug size={20} /> },
];

const adminNav: NavItem[] = [
  { label: 'HR Dashboard', path: '/app/admin', icon: <Users size={20} /> },
  { label: 'Analytics', path: '/app/analytics', icon: <BarChart3 size={20} /> },
];

export const Sidebar: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const location = useLocation();

  const linkClasses = (isActive: boolean) =>
    `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 group relative ${
      isActive
        ? 'bg-primary-600/20 text-primary-400'
        : 'text-(--text-sidebar) hover:bg-(--bg-sidebar-hover) hover:text-(--text-sidebar-active)'
    }`;

  const renderNavGroup = (title: string, items: NavItem[]) => (
    <div className="mb-6">
      {!collapsed && (
        <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-(--text-tertiary)">
          {title}
        </p>
      )}
      <nav className="flex flex-col gap-0.5">
        {items.map(item => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) => linkClasses(isActive)}
            title={collapsed ? item.label : undefined}
          >
            <span className="shrink-0">{item.icon}</span>
            {!collapsed && <span className="truncate">{item.label}</span>}
            {item.badge && !collapsed && (
              <span className="ml-auto bg-primary-500 text-white text-[10px] font-bold px-1.5 py-0.5 rounded-full">
                {item.badge}
              </span>
            )}
            {location.pathname === item.path && (
              <span className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-5 bg-primary-500 rounded-r-full" />
            )}
          </NavLink>
        ))}
      </nav>
    </div>
  );

  return (
    <aside
      className={`h-screen shrink-0 bg-(--bg-sidebar) flex flex-col border-r border-(--border-default) transition-all duration-300 z-40 ${
        collapsed ? 'w-[68px]' : 'w-[240px]'
      }`}
    >
      {/* Logo */}
      <div className="h-16 flex items-center px-4 border-b border-white/5 shrink-0">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-linear-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Zap size={18} className="text-white" />
          </div>
          {!collapsed && (
            <div className="animate-fade-in">
              <h1 className="text-sm font-bold text-white tracking-tight">NovaByte</h1>
              <p className="text-[10px] text-surface-500">AI-Powered Platform</p>
            </div>
          )}
        </div>
      </div>

      {/* Navigation */}
      <div className="flex-1 overflow-y-auto scrollbar-thin px-2 py-4">
        {renderNavGroup('Main', mainNav)}
        {renderNavGroup('Resources', resourceNav)}
        {renderNavGroup('Admin', adminNav)}
      </div>

      {/* AI Assistant Quick Access */}
      {!collapsed && (
        <div className="px-3 pb-3">
          <button className="w-full flex items-center gap-2 px-3 py-2.5 rounded-lg bg-linear-to-r from-primary-600/20 to-accent-600/20 border border-primary-500/20 text-primary-300 text-sm font-medium hover:from-primary-600/30 hover:to-accent-600/30 transition-all">
            <Sparkles size={16} />
            <span>AI Assistant</span>
          </button>
        </div>
      )}

      {/* Collapse Toggle */}
      <div className="p-3 border-t border-white/5 shrink-0">
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="w-full flex items-center justify-center p-2 rounded-lg text-(--text-sidebar) hover:bg-(--bg-sidebar-hover) transition-colors"
        >
          {collapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
        </button>
      </div>
    </aside>
  );
};
