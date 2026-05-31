"use client";
import { useEffect, useState } from 'react';

export default function PastAnalyses() {
  const [history, setHistory] = useState([]);

  useEffect(() => {
    // Fetch past analyses from Gateway
    fetch("http://localhost:8080/history")
      .then(res => res.json())
      .then(data => setHistory(data.results))
      .catch(err => console.error("Error fetching history:", err));
  }, []);

  return (
    <div className="p-8 bg-black min-h-screen text-white">
      <h2 className="text-2xl font-bold mb-6">Past Video Analyses</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {history.map((item: any, index) => (
          <div key={index} className="p-4 bg-zinc-900 border border-zinc-800 rounded-xl">
            <h3 className="font-bold text-blue-400">{item.video_name}</h3>
            <p className="text-sm text-zinc-400">{item.summary}</p>
          </div>
        ))}
      </div>
    </div>
  );
}