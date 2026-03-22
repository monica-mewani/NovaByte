import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Zap, Eye, EyeOff, Mail, Lock, User, ArrowRight } from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import toast from 'react-hot-toast';

export const SignupPage: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const { login } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      // 1. Register User
      await api.register({ username: name, email, password });
      
      // 2. Auto-login
      const tokenData = await api.login({ username: name, password });
      if (tokenData && tokenData.access_token) {
        localStorage.setItem('auth_token', tokenData.access_token);
        const userData = await api.getMe();
        login(tokenData.access_token, userData);
        toast.success("Account created successfully!");
        window.location.href = '/app/profile'; // Or wherever new users go
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Failed to register account");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-(--bg-primary) p-4">
      <div className="w-full max-w-md animate-fade-in">
        <div className="flex items-center gap-2 mb-8 justify-center">
          <div className="w-10 h-10 rounded-xl bg-linear-to-br from-primary-500 to-accent-500 flex items-center justify-center">
            <Zap size={20} className="text-white" />
          </div>
          <span className="text-xl font-bold text-(--text-primary)">NovaByte</span>
        </div>

        <div className="bg-(--bg-card) border border-(--border-default) rounded-2xl p-8 shadow-lg">
          <h2 className="text-2xl font-bold text-(--text-primary) mb-1">Create your account</h2>
          <p className="text-(--text-secondary) mb-6 text-sm">Start your onboarding journey today</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Full Name</label>
              <div className="relative">
                <User size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="John Doe"
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" required />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Email</label>
              <div className="relative">
                <Mail size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="dev@company.com"
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" required />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Password</label>
              <div className="relative">
                <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type={showPassword ? 'text' : 'password'} value={password} onChange={e => setPassword(e.target.value)} placeholder="Min 8 characters"
                  className="w-full pl-10 pr-10 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" required />
                <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)">
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>
            <button type="submit" disabled={isLoading}
              className="w-full flex items-center justify-center gap-2 py-2.5 rounded-lg bg-linear-to-r from-primary-600 to-primary-500 text-white font-medium text-sm hover:from-primary-500 hover:to-primary-400 transition-all disabled:opacity-60 shadow-lg shadow-primary-500/20">
              {isLoading ? <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : <>Create Account <ArrowRight size={16} /></>}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-(--text-secondary)">
            Already have an account? <Link to="/login" className="text-primary-500 hover:text-primary-400 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
};
