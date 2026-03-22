import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  User, Mail, Code, Briefcase, Github, Globe, Clock,
  ChevronRight, ChevronLeft, Check, Save
} from 'lucide-react';
import toast from 'react-hot-toast';
import { api } from '../services/api';

interface ProfileData {
  name: string;
  email: string;
  role: string;
  skills: string[];
  programming_languages: string[];
  tech_stack: string[];
  years_of_experience: number;
  current_projects: string;
  past_experience: string;
  github_username: string;
  preferred_tools: string[];
  timezone: string;
}

const roleFallback = ['Frontend', 'Backend', 'DevOps', 'ML', 'Fullstack'];
const languageFallback = ['JavaScript', 'TypeScript', 'Python', 'Go', 'Rust', 'Java', 'C++', 'C#', 'Ruby', 'PHP', 'Swift', 'Kotlin'];
const skillFallback = ['React', 'Vue', 'Angular', 'Node.js', 'Express', 'FastAPI', 'Django', 'Docker', 'Kubernetes', 'AWS', 'GCP', 'Azure', 'PostgreSQL', 'MongoDB', 'Redis', 'GraphQL', 'REST API', 'CI/CD', 'Git', 'Linux'];
const toolFallback = ['VS Code', 'WebStorm', 'Vim', 'Neovim', 'Emacs', 'Sublime Text', 'IntelliJ', 'PyCharm', 'Figma', 'Postman', 'Docker Desktop', 'iTerm2', 'Windows Terminal'];
const timezoneFallback = ['UTC+5:30 (IST)', 'UTC', 'UTC+0 (GMT)', 'UTC-8 (PST)', 'UTC-5 (EST)'];

const steps = [
  { title: 'Personal Info', icon: <User size={18} /> },
  { title: 'Role & Experience', icon: <Briefcase size={18} /> },
  { title: 'Skills & Tech', icon: <Code size={18} /> },
  { title: 'Preferences', icon: <Globe size={18} /> },
];

export const ProfileSetupPage: React.FC = () => {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [roleOptions, setRoleOptions] = useState<string[]>(roleFallback);
  const [languageOptions, setLanguageOptions] = useState<string[]>(languageFallback);
  const [skillOptions, setSkillOptions] = useState<string[]>(skillFallback);
  const [toolOptions, setToolOptions] = useState<string[]>(toolFallback);
  const [timezones, setTimezones] = useState<string[]>(timezoneFallback);
  const [data, setData] = useState<ProfileData>({
    name: '', email: '', role: '', skills: [], programming_languages: [],
    tech_stack: [], years_of_experience: 0, current_projects: '',
    past_experience: '', github_username: '', preferred_tools: [], timezone: '',
  });

  React.useEffect(() => {
    const load = async () => {
      try {
        const [profile, options] = await Promise.all([api.getProfile(), api.getProfileOptions()]);
        setData(profile);
        setRoleOptions(options.roles?.length ? options.roles : roleFallback);
        setLanguageOptions(options.languages?.length ? options.languages : languageFallback);
        setSkillOptions(options.skills?.length ? options.skills : skillFallback);
        setToolOptions(options.tools?.length ? options.tools : toolFallback);
        setTimezones(options.timezones?.length ? options.timezones : timezoneFallback);
      } catch (e) {
        console.error(e);
      } finally {
        setIsLoading(false);
      }
    };
    load();
  }, []);

  const update = (field: keyof ProfileData, value: unknown) => {
    setData(prev => ({ ...prev, [field]: value }));
  };

  const toggleItem = (field: 'skills' | 'programming_languages' | 'tech_stack' | 'preferred_tools', item: string) => {
    setData(prev => ({
      ...prev,
      [field]: prev[field].includes(item) ? prev[field].filter(i => i !== item) : [...prev[field], item],
    }));
  };

  const handleSaveDraft = async () => {
    try {
      setIsSaving(true);
      await api.updateProfile(data);
      toast.success('Draft saved to backend');
    } catch (e) {
      console.error(e);
    } finally {
      setIsSaving(false);
    }
  };

  const handleSubmit = async () => {
    try {
      setIsSaving(true);
      await api.updateProfile(data);
      toast.success('Profile saved successfully!');
      navigate('/app/dashboard');
    } catch (e) {
      console.error(e);
    } finally {
      setIsSaving(false);
    }
  };

  if (isLoading) {
    return <div className="p-8"><div className="skeleton h-56 w-full" /></div>;
  }

  const ChipSelector: React.FC<{ options: string[]; selected: string[]; field: 'skills' | 'programming_languages' | 'tech_stack' | 'preferred_tools' }> = ({ options, selected, field }) => (
    <div className="flex flex-wrap gap-2">
      {options.map(opt => (
        <button key={opt} type="button" onClick={() => toggleItem(field, opt)}
          className={`px-3 py-1.5 rounded-lg text-sm font-medium border transition-all ${
            selected.includes(opt)
              ? 'bg-primary-500/10 border-primary-500/30 text-primary-500'
              : 'border-(--border-default) text-(--text-secondary) hover:border-primary-500/30'
          }`}>
          {selected.includes(opt) && <Check size={12} className="inline mr-1" />}
          {opt}
        </button>
      ))}
    </div>
  );

  const renderStep = () => {
    switch (currentStep) {
      case 0:
        return (
          <div className="space-y-5 animate-fade-in">
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Full Name *</label>
              <div className="relative">
                <User size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type="text" value={data.name} onChange={e => update('name', e.target.value)} placeholder="John Doe"
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Email *</label>
              <div className="relative">
                <Mail size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type="email" value={data.email} onChange={e => update('email', e.target.value)} placeholder="dev@company.com"
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">GitHub Username</label>
              <div className="relative">
                <Github size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <input type="text" value={data.github_username} onChange={e => update('github_username', e.target.value)} placeholder="octocat"
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" />
              </div>
            </div>
          </div>
        );
      case 1:
        return (
          <div className="space-y-5 animate-fade-in">
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-2">Role *</label>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {roleOptions.map(role => (
                  <button key={role} type="button" onClick={() => update('role', role)}
                    className={`px-4 py-3 rounded-xl text-sm font-medium border transition-all text-center ${
                      data.role === role
                        ? 'bg-primary-500/10 border-primary-500 text-primary-500'
                        : 'border-(--border-default) text-(--text-secondary) hover:border-primary-500/30'
                    }`}>
                    {role}
                  </button>
                ))}
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Years of Experience</label>
              <input type="number" min={0} max={40} value={data.years_of_experience}
                onChange={e => update('years_of_experience', parseInt(e.target.value) || 0)}
                className="w-full px-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" />
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Past Experience</label>
              <textarea value={data.past_experience} onChange={e => update('past_experience', e.target.value)} rows={3} placeholder="Brief description of your past experience..."
                className="w-full px-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all resize-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Current Projects</label>
              <textarea value={data.current_projects} onChange={e => update('current_projects', e.target.value)} rows={2} placeholder="What projects will you be joining?"
                className="w-full px-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all resize-none" />
            </div>
          </div>
        );
      case 2:
        return (
          <div className="space-y-6 animate-fade-in">
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-2">Programming Languages</label>
              <ChipSelector options={languageOptions} selected={data.programming_languages} field="programming_languages" />
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-2">Skills & Frameworks</label>
              <ChipSelector options={skillOptions} selected={data.skills} field="skills" />
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-2">Tech Stack Familiarity</label>
              <ChipSelector options={skillOptions.slice(0, 10)} selected={data.tech_stack} field="tech_stack" />
            </div>
          </div>
        );
      case 3:
        return (
          <div className="space-y-6 animate-fade-in">
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-2">Preferred Tools</label>
              <ChipSelector options={toolOptions} selected={data.preferred_tools} field="preferred_tools" />
            </div>
            <div>
              <label className="block text-sm font-medium text-(--text-primary) mb-1.5">Timezone</label>
              <div className="relative">
                <Clock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
                <select value={data.timezone} onChange={e => update('timezone', e.target.value)}
                  className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-(--border-default) bg-(--bg-secondary) text-(--text-primary) text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all appearance-none">
                  <option value="">Select timezone</option>
                  {timezones.map(tz => <option key={tz} value={tz}>{tz}</option>)}
                </select>
              </div>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="p-6 md:p-8 max-w-3xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-(--text-primary)">Developer Profile Setup</h1>
        <p className="text-(--text-secondary) mt-1">Complete your profile to personalize your onboarding experience</p>
      </div>

      {/* Progress Steps */}
      <div className="flex items-center mb-8 overflow-x-auto pb-2">
        {steps.map((step, i) => (
          <React.Fragment key={step.title}>
            <button
              onClick={() => setCurrentStep(i)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-all ${
                i === currentStep ? 'bg-primary-500/10 text-primary-500' :
                i < currentStep ? 'text-green-500' : 'text-(--text-tertiary)'
              }`}
            >
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs border-2 ${
                i === currentStep ? 'border-primary-500 bg-primary-500/10' :
                i < currentStep ? 'border-green-500 bg-green-500/10' : 'border-(--border-default)'
              }`}>
                {i < currentStep ? <Check size={14} /> : i + 1}
              </div>
              <span className="hidden sm:inline">{step.title}</span>
            </button>
            {i < steps.length - 1 && (
              <div className={`w-8 h-0.5 mx-1 rounded ${i < currentStep ? 'bg-green-500' : 'bg-(--border-default)'}`} />
            )}
          </React.Fragment>
        ))}
      </div>

      {/* Form Card */}
      <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6 md:p-8">
        <div className="flex items-center gap-2 mb-6">
          {steps[currentStep].icon}
          <h2 className="text-lg font-semibold text-(--text-primary)">{steps[currentStep].title}</h2>
        </div>
        {renderStep()}
      </div>

      {/* Navigation */}
      <div className="flex items-center justify-between mt-6">
        <button disabled={isSaving} onClick={handleSaveDraft} className="flex items-center gap-2 px-4 py-2 rounded-lg border border-(--border-default) text-sm font-medium text-(--text-secondary) hover:bg-(--bg-secondary) transition-colors disabled:opacity-50">
          <Save size={16} /> Save Draft
        </button>
        <div className="flex items-center gap-3">
          {currentStep > 0 && (
            <button onClick={() => setCurrentStep(s => s - 1)} className="flex items-center gap-1 px-4 py-2 rounded-lg border border-(--border-default) text-sm font-medium text-(--text-secondary) hover:bg-(--bg-secondary) transition-colors">
              <ChevronLeft size={16} /> Back
            </button>
          )}
          {currentStep < steps.length - 1 ? (
            <button onClick={() => setCurrentStep(s => s + 1)} className="flex items-center gap-1 px-4 py-2.5 rounded-lg bg-primary-500 text-white text-sm font-medium hover:bg-primary-600 transition-colors">
              Next <ChevronRight size={16} />
            </button>
          ) : (
            <button disabled={isSaving} onClick={handleSubmit} className="flex items-center gap-1 px-6 py-2.5 rounded-lg bg-linear-to-r from-primary-500 to-accent-500 text-white text-sm font-medium hover:from-primary-600 hover:to-accent-600 transition-all shadow-lg shadow-primary-500/20 disabled:opacity-50">
              {isSaving ? 'Saving...' : 'Complete Setup'} <Check size={16} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
