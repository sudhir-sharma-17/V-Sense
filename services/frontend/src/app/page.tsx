"use client";
import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Plus, Sparkles, DatabaseZap, Paperclip, X, Clock, Trash2, LayoutPanelLeft, Layers } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import mermaid from 'mermaid';

// Initialize Mermaid
if (typeof window !== 'undefined') {
  mermaid.initialize({
    startOnLoad: true,
    theme: 'base',
    themeVariables: {
      primaryColor: '#6366f1',
      primaryTextColor: '#fff',
      primaryBorderColor: '#4f46e5',
      lineColor: '#cbd5e1',
      secondaryColor: '#f8fafc',
      tertiaryColor: '#fff'
    }
  });
}

const Mermaid = ({ chart }: { chart: string }) => {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (ref.current) {
      mermaid.contentLoaded();
      const renderChart = async () => {
        try {
          const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
          const { svg } = await mermaid.render(id, chart);
          if (ref.current) ref.current.innerHTML = svg;
        } catch (e) {
          console.error("Mermaid render error:", e);
        }
      };
      renderChart();
    }
  }, [chart]);
  return <div key={chart} ref={ref} className="flex justify-center my-6 overflow-x-auto bg-slate-50/50 p-6 rounded-2xl border border-slate-100 shadow-inner" />;
};

type Message = {
  role: 'user' | 'ai';
  text: string;
};

export default function VSenseVisualGuru() {
  const [query, setQuery] = useState("");
  const [activeLink, setActiveLink] = useState(""); 
  const [file, setFile] = useState<File | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [isHistoryLoading, setIsHistoryLoading] = useState(true);
  const [activeAnalysisId, setActiveAnalysisId] = useState<number | null>(null);
  const [extractedData, setExtractedData] = useState<any>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages, loading]);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    setIsHistoryLoading(true);
    try {
      const response = await fetch(`${API_BASE_URL}/history`);
      if (!response.ok) throw new Error("History fetch failed");
      const data = await response.json();
      setHistory(data);
    } catch (error) {
      console.error("Sidebar sync failed:", error);
    } finally {
      setIsHistoryLoading(false);
    }
  };

  const handleSend = async () => {
    if (!query.trim() && !file) return;

    const isYoutubeLink = query.includes("youtube.com") || query.includes("youtu.be");
    const isChatMessage = !isYoutubeLink && !file && activeAnalysisId !== null;

    const currentQuery = query;
    const userText = currentQuery || (file ? `Sent file: ${file.name}` : "");
    const updatedMessages: Message[] = [...messages, { role: 'user', text: userText }];
    
    setMessages(updatedMessages);
    setQuery("");
    setLoading(true);
    
    try {
      let aiText = "";
      if (isChatMessage) {
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ history_id: activeAnalysisId, message: currentQuery }),
        });
        const data = await response.json();
        aiText = data.content;
      } else {
        if (isYoutubeLink) setActiveLink(query);
        const formData = new FormData();
        if (isYoutubeLink || activeLink) formData.append('link', isYoutubeLink ? currentQuery : activeLink);
        formData.append('query', currentQuery || "Deep analysis, brother.");
        if (file) formData.append('file', file);
        
        const response = await fetch(`${API_BASE_URL}/analyze`, { method: 'POST', body: formData });
        const data = await response.json();
        aiText = data.reply;
        if (data.history_id) setActiveAnalysisId(data.history_id);
      }

      // Parse HIDDEN JSON from AI
      const jsonMatch = aiText.match(/---JSON_DATA---([\s\S]*?)---JSON_DATA---/);
      if (jsonMatch) {
         try {
           const parsed = JSON.parse(jsonMatch[1].trim());
           setExtractedData(parsed);
           aiText = aiText.replace(/---JSON_DATA---[\s\S]*?---JSON_DATA---/, "").trim();
         } catch(e) { console.error("JSON Parse fail", e); }
      }

      setMessages([...updatedMessages, { role: 'ai', text: aiText }]);
    } catch (error) {
      setMessages([...updatedMessages, { role: 'ai', text: "🚨 Connection Error: Backend Offline." }]);
    } finally {
      setLoading(false);
      fetchHistory();
    }
  };

  return (
    <div className="flex h-screen bg-[#F8FAFC] font-sans text-slate-800 overflow-hidden">
      
      {/* LEFT SIDEBAR: HISTORY */}
      <aside className="hidden lg:flex w-72 flex-col bg-white border-r border-slate-100 p-6">
        <div className="flex items-center gap-2 mb-8">
          <div className="bg-indigo-600 p-2 rounded-xl shadow-lg shadow-indigo-100">
            <DatabaseZap className="text-white" size={18} />
          </div>
          <h2 className="text-lg font-black tracking-tighter text-slate-900 uppercase">V-Sense</h2>
        </div>
        
        <button onClick={() => { setMessages([]); setActiveLink(""); setExtractedData(null); setActiveAnalysisId(null); }} className="w-full flex items-center justify-center gap-2 bg-slate-900 text-white py-3 rounded-xl text-sm font-bold mb-6 hover:bg-slate-800 transition-colors">
          <Plus size={16} /> New Session
        </button>

        <div className="flex-1 overflow-y-auto space-y-2 pr-2 custom-scrollbar">
          <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest px-1 mb-2">History</p>
          {history.map((item: any, i) => (
            <div key={i} onClick={() => { setActiveAnalysisId(item.id); setMessages([{role:'user', text:item.query},{role:'ai', text:item.summary}]); }} className={`p-3 rounded-xl border cursor-pointer transition-all ${activeAnalysisId === item.id ? 'bg-indigo-50 border-indigo-100' : 'border-transparent hover:bg-slate-50'}`}>
              <p className="text-xs font-bold text-slate-700 truncate">{item.link || "File Analysis"}</p>
              <p className="text-[10px] text-slate-400 mt-1">{item.time}</p>
            </div>
          ))}
        </div>
      </aside>

      {/* CENTER: CHAT */}
      <main className="flex-1 flex flex-col bg-white border-x border-slate-50 shadow-2xl relative">
        <header className="p-4 border-b border-slate-50 flex items-center justify-between px-8 bg-white/80 backdrop-blur-md sticky top-0 z-10">
          <div className="flex items-center gap-3">
            <div className={`w-2 h-2 rounded-full ${loading ? 'bg-amber-400 animate-pulse' : 'bg-emerald-400'}`}></div>
            <span className="text-[11px] font-black uppercase tracking-widest text-slate-400">Guru Monitoring Active</span>
          </div>
          {activeLink && <div className="text-[10px] font-bold text-indigo-500 bg-indigo-50 px-3 py-1 rounded-full truncate max-w-[200px]">{activeLink}</div>}
        </header>

        <section ref={scrollRef} className="flex-1 overflow-y-auto p-8 space-y-12 custom-scrollbar pb-40">
          {messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center py-20">
              <Sparkles className="text-indigo-500 mb-6" size={48} />
              <h1 className="text-4xl font-black text-slate-900 tracking-tighter mb-2">Visual Guru</h1>
              <p className="text-slate-400 font-medium max-w-xs">Drop a video link or file to start your structured learning journey.</p>
            </div>
          ) : (
            messages.map((msg, i) => (
              <div key={i} className={`flex gap-6 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                <div className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 border shadow-sm ${msg.role === 'user' ? 'bg-slate-900 border-slate-800' : 'bg-indigo-50 border-indigo-100'}`}>
                  {msg.role === 'user' ? <User size={18} className="text-white"/> : <Bot size={18} className="text-indigo-600"/>}
                </div>
                <div className={`max-w-[85%] p-7 rounded-3xl text-[15px] leading-relaxed prose prose-slate ${msg.role === 'user' ? 'bg-indigo-600 text-white rounded-tr-none' : 'bg-slate-50 border border-slate-100 rounded-tl-none font-medium'}`}>
                  <ReactMarkdown components={{ code({ className, children }: any) {
                    const match = /language-(\w+)/.exec(className || '');
                    return match && match[1] === 'mermaid' ? <Mermaid chart={String(children).replace(/\n$/, '')} /> : <code className={className}>{children}</code>;
                  }}}>
                    {msg.text}
                  </ReactMarkdown>
                </div>
              </div>
            ))
          )}
          {loading && <div className="flex items-center gap-2 text-indigo-500 font-black text-[10px] tracking-[0.2em] uppercase animate-pulse ml-16">Transcribing & Reasoning...</div>}
        </section>

        {/* INPUT */}
        <div className="absolute bottom-0 left-0 w-full p-6 px-10 bg-gradient-to-t from-white via-white/95 to-transparent">
          <div className="max-w-3xl mx-auto flex items-center bg-white border-2 border-slate-100 rounded-[28px] p-2 pl-4 pr-3 shadow-2xl shadow-indigo-100/20 focus-within:border-indigo-300 transition-all">
            <input type="file" ref={fileInputRef} onChange={(e) => setFile(e.target.files?.[0] || null)} className="hidden" />
            <button onClick={() => fileInputRef.current?.click()} className={`p-3 rounded-full hover:bg-slate-50 transition-colors ${file ? 'text-indigo-600' : 'text-slate-400'}`}><Paperclip size={20}/></button>
            <input value={query} onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && handleSend()} placeholder="Ask anything or paste link..." className="flex-1 bg-transparent border-none outline-none py-3 px-4 text-sm font-semibold text-slate-800" />
            <button onClick={handleSend} className="bg-indigo-600 text-white p-3.5 rounded-[20px] shadow-lg shadow-indigo-200 hover:bg-indigo-700 active:scale-95 transition-all"><Send size={18} /></button>
          </div>
        </div>
      </main>

      {/* RIGHT SIDEBAR: DISCOVERY PANEL */}
      <aside className="hidden xl:flex w-80 flex-col bg-slate-50/50 p-6 border-l border-slate-100">
        <div className="flex items-center gap-2 mb-6">
          <LayoutPanelLeft className="text-slate-400" size={16} />
          <h3 className="text-[11px] font-black uppercase tracking-[0.2em] text-slate-400">Discovery Panel</h3>
        </div>

        {extractedData ? (
          <div className="space-y-8 animate-in fade-in slide-in-from-right-4 duration-700">
            <div>
              <p className="text-[10px] font-black uppercase text-indigo-500 mb-3 tracking-widest">Core Entities</p>
              <div className="flex flex-wrap gap-2">
                {extractedData.entities?.map((e:string, i:number) => <span key={i} className="px-3 py-1.5 bg-white border border-slate-100 rounded-lg text-[11px] font-bold text-slate-600 shadow-sm">{e}</span>)}
              </div>
            </div>
            <div>
              <p className="text-[10px] font-black uppercase text-indigo-500 mb-3 tracking-widest">Key Timeline</p>
              <div className="space-y-3">
                {extractedData.key_dates?.map((d:string, i:number) => (
                  <div key={i} className="flex items-center gap-3 bg-white p-3 rounded-xl border border-slate-100 shadow-sm">
                    <Clock size={12} className="text-slate-300" />
                    <span className="text-[11px] font-bold text-slate-700">{d}</span>
                  </div>
                ))}
              </div>
            </div>
            <div>
               <p className="text-[10px] font-black uppercase text-indigo-500 mb-3 tracking-widest">Concepts</p>
               <ul className="space-y-2">
                 {extractedData.core_concepts?.map((c:string, i:number) => (
                   <li key={i} className="flex items-start gap-2 text-[11px] font-medium text-slate-500 leading-relaxed">
                     <div className="w-1 h-1 rounded-full bg-indigo-400 mt-1.5 shrink-0"></div>
                     {c}
                   </li>
                 ))}
               </ul>
            </div>
          </div>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-center px-4 opacity-40">
            <Layers size={32} className="mb-4 text-slate-300" />
            <p className="text-xs font-bold text-slate-400 italic">No highlights extracted yet. Start an analysis to see insights here.</p>
          </div>
        )}
      </aside>
    </div>
  );
}