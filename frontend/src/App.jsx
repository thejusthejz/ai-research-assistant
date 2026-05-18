import React, { useState } from 'react';
import { Upload, Send, Bot } from 'lucide-react';
import axios from 'axios';

function App() {
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! Upload a PDF and ask me anything about it.' }
  ]);
  const [isUploading, setIsUploading] = useState(false);

  // 1. PDF Upload Function
  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setIsUploading(true);
    try {
      await axios.post('http://127.0.0.1:8000/upload', formData);
      alert("File uploaded and processed successfully!");
    } catch (error) {
      console.error("Upload error", error);
      alert("Failed to upload file.");
    } finally {
      setIsUploading(false);
    }
  };

  // 2. Streaming Chat Function
  const handleSend = async () => {
    if (!query) return;

    const userMessage = { role: 'user', content: query };
    // Add user message and a placeholder for AI
    setMessages((prev) => [...prev, userMessage, { role: 'assistant', content: "..." }]);
    
    const currentQuery = query;
    setQuery("");

    try {
      const response = await fetch(`http://127.0.0.1:8000/chat?q=${encodeURIComponent(currentQuery)}`);
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedText = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        let chunk = decoder.decode(value, { stream: true });
        
        // CLEANING LOGIC: If the backend sends '{"response": "text"}', we strip the JSON noise
        // This is a safety net until your backend is strictly plain text
        if (chunk.includes('{"response":')) {
            chunk = chunk.replace('{"response": "', '').replace('"}', '');
        }

        accumulatedText += chunk;

        // Update the last message in the array (the AI placeholder)
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1].content = accumulatedText;
          return updated;
        });
      }
    } catch (error) {
      console.error("Streaming error", error);
      setMessages((prev) => {
        const updated = [...prev];
        updated[updated.length - 1].content = "Sorry, I encountered an error connecting to the server.";
        return updated;
      });
    }
  };

  return (
    <div className="flex h-screen bg-gray-100 overflow-hidden">
      {/* SIDEBAR */}
      <div className="w-72 bg-slate-900 text-white flex flex-col p-6 shadow-xl">
        <div className="flex items-center gap-3 mb-10">
          <div className="bg-blue-600 p-2 rounded-lg">
            <Bot size={28} className="text-white" />
          </div>
          <h1 className="text-xl font-bold tracking-tight">AI Researcher</h1>
        </div>
        
        <div className="flex-1">
          <p className="text-xs text-slate-400 uppercase tracking-widest font-semibold mb-4">Knowledge Base</p>
          <label className="flex flex-col items-center justify-center gap-3 w-full p-6 border-2 border-dashed border-slate-700 rounded-xl hover:border-blue-500 hover:bg-slate-800/50 cursor-pointer transition-all group">
            <Upload size={24} className="text-slate-400 group-hover:text-blue-400" />
            <span className="text-sm font-medium text-slate-300">
              {isUploading ? "Processing..." : "Upload PDF"}
            </span>
            <input type="file" className="hidden" onChange={handleFileUpload} accept=".pdf" />
          </label>
        </div>

        <div className="pt-6 border-t border-slate-800">
          <div className="bg-slate-800 p-3 rounded-lg text-[10px] text-slate-400 text-center leading-relaxed">
            POWERED BY <br/> 
            <span className="text-blue-400 font-bold text-xs">GEMINI 2.5 FLASH</span>
          </div>
        </div>
      </div>

      {/* MAIN CHAT AREA */}
      <div className="flex-1 flex flex-col relative">
        {/* Messages Container */}
        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          <div className="max-w-3xl mx-auto space-y-6">
            {messages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-in fade-in slide-in-from-bottom-2 duration-300`}>
                <div className={`max-w-[85%] p-5 rounded-2xl shadow-sm leading-relaxed ${
                  msg.role === 'user' 
                    ? 'bg-blue-600 text-white rounded-tr-none' 
                    : 'bg-white border border-gray-200 text-gray-800 rounded-tl-none'
                }`}>
                  <p className="text-[15px] whitespace-pre-line">{msg.content}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Floating Input Bar */}
        <div className="p-6 bg-gradient-to-t from-gray-100 via-gray-100 to-transparent">
          <div className="max-w-3xl mx-auto relative group">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Ask about your research papers..."
              className="w-full p-4 pl-6 pr-16 bg-white border border-gray-200 rounded-2xl shadow-lg focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all text-gray-700 placeholder-gray-400"
            />
            <button 
              onClick={handleSend}
              disabled={!query}
              className="absolute right-3 top-1/2 -translate-y-1/2 bg-blue-600 text-white p-2.5 rounded-xl hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all shadow-md"
            >
              <Send size={20} />
            </button>
          </div>
          <p className="text-center text-[10px] text-gray-400 mt-4">
            AI can make mistakes. Check important info.
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;