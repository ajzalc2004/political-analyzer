import React, { useState, useRef } from "react";
import axios from "axios";
import { 
  Play, BarChart3, Clock, AlertTriangle, Loader2, Upload, ExternalLink, ShieldCheck, Zap 
} from "lucide-react";

export default function PoliticalReelAnalyzerUI() {
  const fileInputRef = useRef(null);
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [videoUrl, setVideoUrl] = useState("");
  const [analysis, setAnalysis] = useState(null);

  // Constants for MITS Portfolio
  const API_BASE_URL = "http://127.0.0.1:8000/api/v1"; 

  const formatVideoUrl = (rawUrl) => {
    if (!rawUrl) return "";
    try {
      const regExp = /^.*(youtu\.be\/|v\/|u\/\w\/|embed\/|shorts\/|watch\?v=|&v=)([^#&?]*).*/;
      const match = rawUrl.match(regExp);
      if (match && match[2].length === 11) {
        return `https://www.youtube-nocookie.com/embed/${match[2]}`;
      }
      return rawUrl;
    } catch (e) { return rawUrl; }
  };

  const seekTo = (timeStr) => {
    if (!timeStr) return;
    const [m, s] = timeStr.split(':').map(Number);
    const seconds = m * 60 + s;
    if (videoUrl.includes("embed")) {
      const baseUrl = videoUrl.split('?')[0];
      setVideoUrl(`${baseUrl}?start=${seconds}&autoplay=1`);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!url) return;
    
    setVideoUrl(formatVideoUrl(url)); 
    setLoading(true); 
    setStatus("Auditing Rhetoric & Reality..."); 
    setAnalysis(null);

    try {
      const res = await axios.post(`${API_BASE_URL}/analyze-url`, 
        { url: url }, 
        { timeout: 0 }
      );
      
      if (res.data.status === "success" && res.data.analysis) {
        setAnalysis(res.data.analysis);
      } else if (res.data.status === "error") {
        alert(`Analysis Error: ${res.data.message || "Unknown error"}`);
      } else {
        alert("Analysis completed but no results.");
      }
    } catch (err) {
      console.error("Connection Error:", err);
      alert("Analysis failed. Ensure the FastAPI backend is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setLoading(true);
    setStatus("Transcribing Uploaded Media...");
    const formData = new FormData();
    formData.append("video", file);

    try {
      const res = await axios.post(`${API_BASE_URL}/analyze-video`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 0
      });
      if (res.data.status === "success" && res.data.analysis) {
        setAnalysis(res.data.analysis);
      } else if (res.data.status === "error") {
        alert(`Upload Error: ${res.data.message || "Unknown error"}`);
      } else {
        alert("Analysis completed but no results.");
      }
    } catch (err) {
      console.error("Upload Error:", err);
      alert("Upload failed. Ensure the backend is running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-[#0B1220] text-gray-200 overflow-hidden font-sans">
      <aside className="w-64 bg-[#0E1628] border-r border-white/10 p-5 flex flex-col gap-6">
        <div className="text-xl font-bold flex items-center gap-2">
          <Zap className="text-blue-500 fill-blue-500"/> PRA
        </div>
        <nav className="flex flex-col gap-3 text-sm">
          <SidebarItem active icon={<Play size={16}/>} label="Analyze"/>
          <SidebarItem icon={<Clock size={16}/>} label="History"/>
          <SidebarItem icon={<BarChart3 size={16}/>} label="Reports"/>
        </nav>
      </aside>

      <div className="flex-1 flex flex-col h-full overflow-hidden">
        <header className="h-16 border-b border-white/10 flex items-center justify-between px-8">
          <h1 className="text-lg font-semibold tracking-tight">Discourse Auditor</h1>
          {loading && (
            <div className="flex items-center gap-3 text-blue-400 animate-pulse font-bold">
              <Loader2 className="animate-spin"/> {status}
            </div>
          )}
        </header>

        <main className="p-8 grid grid-cols-12 gap-6 overflow-y-auto flex-1 custom-scrollbar">
          <div className="col-span-12 flex gap-3 bg-[#111827] p-5 rounded-2xl border border-white/10 shadow-xl">
            <input 
              className="flex-1 bg-transparent outline-none text-white text-sm" 
              placeholder="Paste Political Video Link..." 
              value={url} 
              onChange={e => setUrl(e.target.value)} 
            />
            <button 
              onClick={handleAnalyze} 
              className="bg-blue-600 px-8 py-2 rounded-xl font-bold hover:bg-blue-500 transition-all"
            >
              Audit
            </button>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="hidden" 
              onChange={handleFileUpload}
            />
            <button 
              onClick={() => fileInputRef.current.click()} 
              className="border border-white/10 px-4 rounded-xl"
            >
              <Upload size={18}/>
            </button>
          </div>

          <div className="col-span-12 lg:col-span-7 bg-[#111827] p-4 rounded-2xl border border-white/10 shadow-2xl aspect-video relative">
            {videoUrl ? (
              <iframe src={videoUrl} width="100%" height="100%" className="rounded-xl" title="Political Audit Source" allowFullScreen />
            ) : (
              <div className="h-full flex items-center justify-center text-gray-600 italic">Waiting for input content...</div>
            )}
          </div>

          <div className="col-span-12 lg:col-span-5 flex flex-col gap-4">
            {!loading && !analysis && (
              <div className="bg-[#111827] p-6 rounded-2xl border border-white/10 text-center text-gray-500">
                Paste a video URL and click <strong>Audit</strong> to start analysis.
              </div>
            )}
            {/* FIXED: Meters now correctly receive scores */}
            <Meter title="Emotional Manipulation" score={analysis?.emotional_manipulation_score} />
            <Meter title="Political Bias" score={analysis?.bias_score} isBias />
            
            <Card title="Fact-Check Log & Evidence">
              <div className="space-y-4 max-h-[350px] overflow-y-auto pr-2 custom-scrollbar">
                {analysis?.historical_claims?.map((c, i) => (
                  <div key={i} className="bg-[#0B1220] p-4 rounded-xl border border-white/5 hover:border-blue-500/20 transition-all">
                    <div className="flex justify-between items-center mb-2">
                      <span onClick={() => seekTo(c.timestamp)} className="text-xs text-blue-400 cursor-pointer font-mono hover:underline">[{c.timestamp}]</span>
                      <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded ${c.truth_status === 'Accurate' ? 'bg-green-500/10 text-green-400' : 'bg-yellow-500/10 text-yellow-400'}`}>
                        {c.truth_status}
                      </span>
                    </div>
                    <p className="text-sm italic text-gray-200 mb-2">"{c.claim_made}"</p>
                    {c.historical_correction && (
                      <div className="p-3 bg-blue-500/5 border-l-2 border-blue-500 text-xs text-gray-400 leading-relaxed mb-2">
                        {c.historical_correction}
                      </div>
                    )}
                    {c.evidence_url && (
                      <a href={c.evidence_url} target="_blank" rel="noreferrer" className="text-[10px] text-gray-500 flex items-center gap-1 font-bold uppercase">
                        <ExternalLink size={10}/> Verify Source
                      </a>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          </div>

          <div className="col-span-12 bg-[#111827] p-6 rounded-2xl border border-white/10 shadow-xl">
            <div className="flex items-center gap-2 mb-6 text-red-400">
              <ShieldCheck size={18}/> 
              <h3 className="font-bold uppercase tracking-widest text-sm text-gray-400">Logical Fallacy Audit</h3>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {analysis?.fallacies?.map((f, i) => (
                <div key={i} onClick={() => seekTo(f.timestamp)} className="cursor-pointer group bg-[#0B1220] p-4 rounded-xl border border-red-500/10 hover:border-red-500/40 transition-all">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-mono bg-red-400/10 px-2 py-1 rounded text-red-400">[{f.timestamp}]</span>
                    <span className="font-bold text-sm text-white">{f.type || "Logical Fallacy"}</span>
                  </div>
                  <p className="text-xs text-gray-400 leading-relaxed">{f.explanation}</p>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

// FIXED: Meter component logic to ensure bar fills correctly
function Meter({ title, score = 0, isBias = false }) {
  const s = Number(score) || 0;
  const level = s < 0.33 ? "Low" : s < 0.66 ? "Medium" : "High";
  
  // Logic to determine fill color
  const fillColor = isBias ? "bg-blue-500" : s < 0.33 ? "bg-green-400" : s < 0.66 ? "bg-yellow-400" : "bg-red-400";
  const textColor = s < 0.33 ? "text-green-400" : s < 0.66 ? "text-yellow-400" : "text-red-400";

  return (
    <Card title={title}>
      <div className="flex justify-between text-[10px] text-gray-500 font-bold mb-2 uppercase">
        <span>Objective</span>
        <span>Extreme</span>
      </div>
      <div className="h-2 bg-white/5 rounded-full overflow-hidden mb-4 border border-white/5 relative">
        <div 
          className={`h-full transition-all duration-1000 ${fillColor}`} 
          style={{ width: `${Math.max(s, 0.05) * 100}%` }} 
        />
      </div>
      <div className="flex justify-between items-end">
        <div>
          <span className="text-[10px] text-gray-500 block uppercase font-bold">Category</span>
          <span className={`text-xl font-black uppercase ${textColor}`}>{level}</span>
        </div>
        <div className="text-right">
          <span className="text-[10px] text-gray-500 block uppercase font-bold">Score</span>
          <span className="text-2xl font-mono font-bold">{s.toFixed(2)}</span>
        </div>
      </div>
    </Card>
  );
}

function SidebarItem({ icon, label, active }) { 
  return <div className={`flex items-center gap-2 px-3 py-2.5 rounded-xl cursor-pointer transition-all ${active ? "bg-blue-600 text-white shadow-lg" : "text-gray-400 hover:bg-white/5"}`}>{icon} {label}</div>; 
}

function Card({ title, children }) { 
  return <div className="bg-[#111827] p-5 rounded-2xl border border-white/10"><h3 className="text-[10px] font-bold text-gray-500 uppercase mb-4 tracking-widest">{title}</h3>{children}</div>; 
}