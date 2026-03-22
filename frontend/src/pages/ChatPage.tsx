import React, { useEffect, useRef, useState } from 'react';
import { Send, Bot, User, Sparkles, RotateCcw } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { api } from '../services/api';
import type { ChatMessage } from '../types';

export const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [chatHistory, setChatHistory] = useState<{ id: string; title: string; date: string }[]>([]);
  const [activeTools, setActiveTools] = useState<string[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const ensureSession = async (): Promise<string | null> => {
    if (sessionId) return sessionId;

    try {
      const created = await api.createSession({});
      const sid = created.session_id as string;
      setSessionId(sid);

      // Refresh sidebar history after creating the first session.
      const sessions = await api.getSessions();
      setChatHistory(
        sessions.map((s: { session_id: string; employee_email: string; started_at: string }) => ({
          id: s.session_id,
          title: s.employee_email,
          date: new Date(s.started_at).toLocaleDateString(),
        }))
      );

      return sid;
    } catch (e) {
      console.error(e);
      return null;
    }
  };

  useEffect(() => {
    const init = async () => {
      try {
        const sessions = await api.getSessions();
        if (sessions.length > 0) {
          const sid = sessions[0].session_id;
          setSessionId(sid);
          const history = await api.getChatHistory(sid);
          history.sort((a: ChatMessage, b: ChatMessage) => new Date(a.timestamp || 0).getTime() - new Date(b.timestamp || 0).getTime());
          setMessages(history);
          setChatHistory(sessions.map((s: { session_id: string; employee_email: string; started_at: string }) => ({
            id: s.session_id,
            title: s.employee_email,
            date: new Date(s.started_at).toLocaleDateString(),
          })));
        } else {
          await ensureSession();
        }
      } catch (e) { console.error(e); }
    };
    
    init();
    // Run once on mount.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const activeSessionId = sessionId ?? await ensureSession();
    if (!activeSessionId) return;

    const content = input.trim();
    setInput('');
    const userMsgId = `user_${Date.now()}`;
    const userMsg: ChatMessage = {
      id: userMsgId, session_id: activeSessionId, role: 'user',
      content, timestamp: new Date().toISOString(),
    };
    
    // Add user message & placeholder AI message
    const aiMsgId = `ai_${Date.now()}`;
    const initialAiMsg: ChatMessage = {
      id: aiMsgId, session_id: activeSessionId, role: 'assistant',
      content: '', timestamp: new Date().toISOString(),
    };
    
    setMessages(prev => [...prev, userMsg, initialAiMsg]);
    setIsLoading(true);
    setActiveTools([]);

    try {
      await api.sendMessageStream(
        activeSessionId,
        content,
        (chunk) => {
          // Update the AI message chunk by chunk, replacing entirely as backend sends full buffer
          setMessages(prev => prev.map(m => m.id === aiMsgId ? { ...m, content: chunk } : m));
        },
        (toolName) => {
          setActiveTools(prev => [...prev, toolName]);
        },
        () => {
          // Keep tool badges visible briefly, then clear them once all results are processed
          setTimeout(() => setActiveTools([]), 2000);
        }
      );
    } catch (e) { 
        console.error(e); 
        setMessages(prev => prev.map(m => m.id === aiMsgId ? { ...m, content: 'Sorry, an error occurred while generating the response.' } : m));
    }
    finally { 
        setIsLoading(false); 
        setActiveTools([]);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const suggestions = [
    'What should I set up first?',
    'Show me the team structure',
    'How do I access the codebase?',
    'What are the coding standards?',
  ];

  return (
    <div className="flex h-full">
      {/* Chat History Sidebar */}
      <div className="hidden lg:flex w-72 flex-col border-r border-(--border-default) bg-(--bg-secondary)">
        <div className="p-4 border-b border-(--border-default)">
          <h2 className="text-sm font-semibold text-(--text-primary)">Chat History</h2>
        </div>
        <div className="flex-1 overflow-y-auto scrollbar-thin p-2">
          {chatHistory.map(chat => (
            <button key={chat.id}
              onClick={() => setSessionId(chat.id)}
              className={`w-full text-left px-3 py-2.5 rounded-lg mb-1 transition-colors ${
                chat.id === sessionId
                  ? 'bg-primary-500/10 text-primary-500'
                  : 'text-(--text-secondary) hover:bg-(--bg-tertiary)'
              }`}
            >
              <p className="text-sm font-medium truncate">{chat.title}</p>
              <p className="text-xs text-(--text-tertiary)">{chat.date}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Chat Main */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto scrollbar-thin">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full p-8 animate-fade-in">
              <div className="w-16 h-16 rounded-2xl bg-linear-to-br from-primary-500/20 to-accent-500/20 flex items-center justify-center mb-4">
                <Sparkles size={28} className="text-primary-500" />
              </div>
              <h2 className="text-xl font-bold text-(--text-primary) mb-2">AI Onboarding Assistant</h2>
              <p className="text-(--text-secondary) text-sm text-center max-w-md mb-8">
                I'm here to guide you through your onboarding journey. Ask me anything about the company, your team, or your setup.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 max-w-lg">
                {suggestions.map(s => (
                  <button key={s} onClick={() => { setInput(s); inputRef.current?.focus(); }}
                    className="px-4 py-3 rounded-xl border border-(--border-default) text-sm text-(--text-secondary) hover:bg-(--bg-secondary) hover:border-primary-500/30 transition-all text-left">
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto py-6 px-4 space-y-1">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex gap-3 py-4 animate-fade-in ${msg.role === 'user' ? 'justify-end' : ''}`}>
                  {msg.role !== 'user' && (
                    <div className="w-8 h-8 rounded-lg bg-linear-to-br from-primary-500 to-accent-500 flex items-center justify-center shrink-0">
                      <Bot size={16} className="text-white" />
                    </div>
                  )}
                  <div className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                    msg.role === 'user'
                      ? 'bg-primary-500 text-white rounded-br-md'
                      : 'bg-(--bg-secondary) text-(--text-primary) rounded-bl-md border border-(--border-default)'
                  }`}>
                    {msg.role === 'user' ? (
                      <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                    ) : (
                      <div className="text-sm prose prose-sm dark:prose-invert max-w-none prose-p:my-1 prose-ul:my-1 prose-ol:my-1 prose-li:my-0.5 prose-headings:my-2">
                        {msg.content ? (
                          <ReactMarkdown>{msg.content}</ReactMarkdown>
                        ) : (
                          // If content is empty but it is the active streaming message
                          <div className="flex items-center gap-1.5 h-6">
                            <div className="w-2 h-2 bg-(--text-tertiary) rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                            <div className="w-2 h-2 bg-(--text-tertiary) rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                            <div className="w-2 h-2 bg-(--text-tertiary) rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                          </div>
                        )}
                      </div>
                    )}
                    {msg.timestamp && (
                      <p className={`text-[10px] mt-1.5 ${msg.role === 'user' ? 'text-white/60' : 'text-(--text-tertiary)'}`}>
                        {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    )}
                  </div>
                  {msg.role === 'user' && (
                    <div className="w-8 h-8 rounded-lg bg-surface-600 flex items-center justify-center shrink-0">
                      <User size={16} className="text-white" />
                    </div>
                  )}
                </div>
              ))}
              {/* Tool Execution Badges */}
              {activeTools.length > 0 && (
                <div className="flex flex-col gap-2 py-2 px-12 animate-fade-in pl-14">
                  {activeTools.map((tool, i) => (
                    <div key={i} className="flex items-center gap-2 text-xs font-medium text-amber-500 bg-amber-500/10 px-3 py-1.5 rounded-full w-max">
                      <span className="animate-spin text-amber-500">⚙️</span>
                      {tool === 'get_checklist' && 'Checking your checklist...'}
                      {tool === 'update_checklist_item' && 'Updating task status...'}
                      {tool === 'get_progress' && 'Fetching progress data...'}
                      {tool === 'retrieve_knowledge' && 'Searching knowledge base...'}
                      {tool === 'generate_email_summary' && 'Preparing HR summary...'}
                      {![ 'get_checklist', 'update_checklist_item', 'get_progress', 'retrieve_knowledge', 'generate_email_summary'].includes(tool) && `Using tool: ${tool}...`}
                    </div>
                  ))}
                </div>
              )}
              <div ref={bottomRef} />
            </div>
          )}
        </div>

        {/* Input Bar */}
        <div className="border-t border-(--border-default) p-4 bg-(--bg-primary)">
          <div className="max-w-3xl mx-auto relative">
            <div className="flex items-end gap-2 p-2 rounded-2xl border border-(--border-default) bg-(--bg-secondary) focus-within:ring-2 focus-within:ring-primary-500/50 focus-within:border-primary-500/50 transition-all">
              <textarea
                ref={inputRef}
                id="chat-message-input"
                name="chatMessage"
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type your message..."
                rows={1}
                className="flex-1 bg-transparent text-sm text-(--text-primary) placeholder:text-(--text-tertiary) focus:outline-none resize-none px-2 py-1.5 max-h-32"
                style={{ minHeight: '36px' }}
              />
              <div className="flex items-center gap-1 pb-1">
                <button
                  onClick={() => { setMessages([]); }}
                  className="p-2 rounded-lg text-(--text-tertiary) hover:text-(--text-secondary) hover:bg-(--bg-tertiary) transition-colors"
                  title="Clear chat"
                >
                  <RotateCcw size={16} />
                </button>
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || isLoading}
                  className="p-2 rounded-lg bg-primary-500 text-white hover:bg-primary-600 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <Send size={16} />
                </button>
              </div>
            </div>
            <p className="text-xs text-(--text-tertiary) text-center mt-2">
              AI assistant may make mistakes. Please verify important information.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
