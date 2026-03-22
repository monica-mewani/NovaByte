import React, { useState } from 'react';
import { Search, BookOpen, FileText, Code, Shield, Sparkles, ExternalLink } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { api } from '../services/api';
import type { KnowledgeArticle } from '../types';

const categoryIcons: Record<string, React.ReactNode> = {
  'Getting Started': <BookOpen size={18} />,
  'Coding Standards': <Code size={18} />,
  'Architecture': <FileText size={18} />,
  'Security': <Shield size={18} />,
};

export const KnowledgeBasePage: React.FC = () => {
  const [articles, setArticles] = useState<KnowledgeArticle[]>([]);
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null);
  const [selectedArticle, setSelectedArticle] = useState<KnowledgeArticle | null>(null);
  const [aiAnswer, setAiAnswer] = useState('');
  const [isAsking, setIsAsking] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  React.useEffect(() => {
    const load = async () => {
      try {
        const data = await api.getKnowledgeArticles();
        setArticles(data);
      } catch (e) {
        console.error(e);
      } finally {
        setIsLoading(false);
      }
    };
    load();
  }, []);

  const categories = [...new Set(articles.map(a => a.category))];

  const filtered = articles.filter(a => {
    if (selectedCategory && a.category !== selectedCategory) return false;
    if (search) {
      const q = search.toLowerCase();
      return a.title.toLowerCase().includes(q) || a.tags.some(t => t.includes(q)) || a.content.toLowerCase().includes(q);
    }
    return true;
  });

  const handleAskAI = async () => {
    if (!search.trim()) return;
    setIsAsking(true);
    setAiAnswer('');
    try {
      const result = await api.askKnowledge(search);
      setAiAnswer(result.answer || 'No relevant answer found.');
    } catch (e) {
      console.error(e);
      setAiAnswer('I could not fetch an answer right now. Please try again.');
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-(--text-primary)">Knowledge Base</h1>
        <p className="text-(--text-secondary) mt-1">Search company documentation and get AI-powered answers</p>
      </div>

      {/* Search with AI */}
      <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-6 mb-8">
        <div className="flex gap-3">
          <div className="relative flex-1">
            <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-(--text-tertiary)" />
            <input type="text" value={search} onChange={e => setSearch(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleAskAI()}
              placeholder="Search documentation or ask a question..."
              className="w-full pl-10 pr-4 py-3 rounded-xl border border-(--border-default) bg-(--bg-secondary) text-sm text-(--text-primary) focus:outline-none focus:ring-2 focus:ring-primary-500 transition-all" />
          </div>
          <button onClick={handleAskAI} disabled={isAsking || !search.trim()}
            className="flex items-center gap-2 px-5 py-3 rounded-xl bg-linear-to-r from-primary-500 to-accent-500 text-white text-sm font-medium hover:from-primary-600 hover:to-accent-600 transition-all disabled:opacity-50">
            <Sparkles size={16} />
            {isAsking ? 'Thinking...' : 'Ask AI'}
          </button>
        </div>
        {aiAnswer && (
          <div className="mt-4 p-4 rounded-xl bg-primary-500/5 border border-primary-500/10 animate-fade-in">
            <div className="flex items-center gap-2 mb-2">
              <Sparkles size={16} className="text-primary-500" />
              <span className="text-sm font-semibold text-primary-500">AI Answer</span>
            </div>
            <div className="text-sm text-(--text-primary) prose prose-sm dark:prose-invert max-w-none">
              <ReactMarkdown>{aiAnswer}</ReactMarkdown>
            </div>
          </div>
        )}
      </div>

      <div className="flex gap-6">
        {/* Categories Sidebar */}
        <div className="hidden md:block w-56 shrink-0">
          <h3 className="text-sm font-semibold text-(--text-primary) mb-3">Categories</h3>
          <button onClick={() => setSelectedCategory(null)}
            className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${!selectedCategory ? 'bg-primary-500/10 text-primary-500 font-medium' : 'text-(--text-secondary) hover:bg-(--bg-secondary)'}`}>
            All Articles
          </button>
          {categories.map(cat => (
            <button key={cat} onClick={() => setSelectedCategory(cat)}
              className={`w-full flex items-center gap-2 text-left px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${selectedCategory === cat ? 'bg-primary-500/10 text-primary-500 font-medium' : 'text-(--text-secondary) hover:bg-(--bg-secondary)'}`}>
              {categoryIcons[cat] || <FileText size={18} />}
              {cat}
            </button>
          ))}
        </div>

        {/* Articles Grid */}
        <div className="flex-1">
          {isLoading ? (
            <div className="text-center py-16">
              <BookOpen size={48} className="text-(--text-tertiary) mx-auto mb-3" />
              <p className="text-(--text-primary) font-medium">Loading knowledge base...</p>
            </div>
          ) : selectedArticle ? (
            <div className="animate-fade-in">
              <button onClick={() => setSelectedArticle(null)}
                className="text-sm text-primary-500 hover:text-primary-400 mb-4 flex items-center gap-1">
                ← Back to articles
              </button>
              <div className="bg-(--bg-card) border border-(--border-default) rounded-xl p-8">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs px-2 py-0.5 rounded-full bg-primary-500/10 text-primary-500 font-medium">{selectedArticle.category}</span>
                </div>
                <h2 className="text-xl font-bold text-(--text-primary) mt-2 mb-6">{selectedArticle.title}</h2>
                <div className="prose prose-sm dark:prose-invert max-w-none">
                  <ReactMarkdown>{selectedArticle.content}</ReactMarkdown>
                </div>
                <div className="mt-6 pt-4 border-t border-(--border-default) flex flex-wrap gap-2">
                  {selectedArticle.tags.map(tag => (
                    <span key={tag} className="text-xs px-2 py-1 rounded-full bg-(--bg-tertiary) text-(--text-secondary)">#{tag}</span>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {filtered.map(article => (
                <button key={article.id} onClick={() => setSelectedArticle(article)}
                  className="bg-(--bg-card) border border-(--border-default) rounded-xl p-5 text-left hover:shadow-md hover:border-primary-500/20 transition-all group">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs px-2 py-0.5 rounded-full bg-primary-500/10 text-primary-500 font-medium">{article.category}</span>
                    <ExternalLink size={14} className="text-(--text-tertiary) group-hover:text-primary-500 transition-colors" />
                  </div>
                  <h3 className="text-sm font-semibold text-(--text-primary) group-hover:text-primary-500 transition-colors mb-2">{article.title}</h3>
                  <p className="text-xs text-(--text-secondary) line-clamp-2">{article.content.replace(/[#*`]/g, '').slice(0, 120)}...</p>
                  <div className="mt-3 flex gap-1.5">
                    {article.tags.slice(0, 3).map(tag => (
                      <span key={tag} className="text-[10px] px-1.5 py-0.5 rounded bg-(--bg-tertiary) text-(--text-tertiary)">#{tag}</span>
                    ))}
                  </div>
                </button>
              ))}
              {filtered.length === 0 && (
                <div className="col-span-2 text-center py-16">
                  <BookOpen size={48} className="text-(--text-tertiary) mx-auto mb-3" />
                  <p className="text-(--text-primary) font-medium">No articles found</p>
                  <p className="text-sm text-(--text-secondary)">Try a different search term</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
