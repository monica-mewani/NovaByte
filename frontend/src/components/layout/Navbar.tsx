import React, { useState, useRef, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Bell, Moon, Sun, Search, ChevronRight, Settings, LogOut } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';
import { useAuth } from '../../contexts/AuthContext';

const breadcrumbMap: Record<string, string> = {
  '/app/dashboard': 'Dashboard',
  '/app/chat': 'AI Chat',
  '/app/checklist': 'Checklist',
  '/app/profile': 'Profile Setup',
  '/app/knowledge': 'Knowledge Base',
  '/app/admin': 'HR Dashboard',
  '/app/timeline': 'Timeline',
  '/app/integrations': 'Integrations',
  '/app/analytics': 'Analytics',
  '/app/settings': 'Settings',
  '/app/roadmap': 'Onboarding Roadmap',
};

export const Navbar: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showSearch, setShowSearch] = useState(false);
  const userMenuRef = useRef<HTMLDivElement>(null);
  const notifRef = useRef<HTMLDivElement>(null);

  const currentPage = breadcrumbMap[location.pathname] || 'Dashboard';
  const userLabel = (user?.username || user?.email || 'User').trim();
  const userInitial = userLabel.charAt(0).toUpperCase();

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (userMenuRef.current && !userMenuRef.current.contains(e.target as Node)) setShowUserMenu(false);
      if (notifRef.current && !notifRef.current.contains(e.target as Node)) setShowNotifications(false);
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const notifications = [
    { id: 1, text: 'Environment setup completed', time: '2 min ago', unread: true },
    { id: 2, text: 'New task assigned: Review codebase', time: '1 hr ago', unread: true },
    { id: 3, text: 'Meeting scheduled with mentor', time: '3 hrs ago', unread: false },
  ];

  return (
    <header className="h-14 flex items-center justify-between px-6 border-b border-(--border-default) bg-(--bg-primary) shrink-0 z-30">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-sm">
        <span className="text-(--text-tertiary)">Home</span>
        <ChevronRight size={14} className="text-(--text-tertiary)" />
        <span className="font-medium text-(--text-primary)">{currentPage}</span>
      </div>

      {/* Actions */}
      <div className="flex items-center gap-1">
        {/* Search */}
        <div className="relative">
          {showSearch && (
            <input
              type="text"
              placeholder="Search..."
              autoFocus
              onBlur={() => setShowSearch(false)}
              className="absolute right-10 top-1/2 -translate-y-1/2 w-64 px-3 py-1.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-sm text-(--text-primary) focus:outline-none focus:ring-2 focus:ring-primary-500 animate-fade-in"
            />
          )}
          <button
            onClick={() => setShowSearch(!showSearch)}
            className="p-2 rounded-lg text-(--text-secondary) hover:bg-(--bg-tertiary) transition-colors"
          >
            <Search size={18} />
          </button>
        </div>

        {/* Theme Toggle */}
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg text-(--text-secondary) hover:bg-(--bg-tertiary) transition-colors"
          title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
        >
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
        </button>

        {/* Notifications */}
        <div className="relative" ref={notifRef}>
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 rounded-lg text-(--text-secondary) hover:bg-(--bg-tertiary) transition-colors relative"
          >
            <Bell size={18} />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-red-500 rounded-full" />
          </button>
          {showNotifications && (
            <div className="absolute right-0 top-11 w-80 bg-(--bg-card) border border-(--border-default) rounded-xl shadow-lg overflow-hidden animate-fade-in z-50">
              <div className="px-4 py-3 border-b border-(--border-default) flex items-center justify-between">
                <h3 className="text-sm font-semibold text-(--text-primary)">Notifications</h3>
                <span className="text-xs text-primary-500 cursor-pointer hover:text-primary-400">Mark all read</span>
              </div>
              <div className="max-h-64 overflow-y-auto">
                {notifications.map(n => (
                  <div key={n.id} className={`px-4 py-3 hover:bg-(--bg-secondary) transition-colors cursor-pointer ${n.unread ? 'border-l-2 border-primary-500' : ''}`}>
                    <p className="text-sm text-(--text-primary)">{n.text}</p>
                    <p className="text-xs text-(--text-tertiary) mt-0.5">{n.time}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* User Menu */}
        <div className="relative ml-2" ref={userMenuRef}>
          <button
            onClick={() => setShowUserMenu(!showUserMenu)}
            className="flex items-center gap-2 p-1 rounded-lg hover:bg-(--bg-tertiary) transition-colors"
          >
            <div className="w-8 h-8 rounded-full bg-linear-to-br from-primary-500 to-accent-500 flex items-center justify-center text-white text-sm font-bold">
              {userInitial}
            </div>
          </button>
          {showUserMenu && (
            <div className="absolute right-0 top-11 w-56 bg-(--bg-card) border border-(--border-default) rounded-xl shadow-lg overflow-hidden animate-fade-in z-50">
              <div className="px-4 py-3 border-b border-(--border-default)">
                <p className="text-sm font-semibold text-(--text-primary)">{user?.username || 'Developer'}</p>
                <p className="text-xs text-(--text-tertiary)">{user?.email || 'dev@company.com'}</p>
              </div>
              <div className="py-1">
                {[
                  {
                    icon: <Settings size={16} />,
                    label: 'Settings',
                    action: () => {
                      setShowUserMenu(false);
                      navigate('/app/settings');
                    },
                  },
                  {
                    icon: <LogOut size={16} />,
                    label: 'Sign Out',
                    action: () => {
                      setShowUserMenu(false);
                      logout();
                    },
                  },
                ].map(item => (
                  <button
                    key={item.label}
                    onClick={item.action}
                    className="w-full flex items-center gap-2.5 px-4 py-2 text-sm text-(--text-secondary) hover:bg-(--bg-secondary) transition-colors"
                  >
                    {item.icon}
                    {item.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
