import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Dashboard from './components/Dashboard';
import TrainingPipeline from './components/TrainingPipeline';
import { BarChart3, Cpu, Database, ChevronRight } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

function App() {
  const [activeTab, setActiveTab] = useState('forecasting');
  const [workspaces, setWorkspaces] = useState([]);
  const [activeJobId, setActiveJobId] = useState(null);

  const fetchWorkspaces = async () => {
    try {
      const res = await axios.get(`${API_BASE}/workspaces`);
      setWorkspaces(res.data);
      if (res.data.length > 0 && !activeJobId) {
        setActiveJobId(res.data[0].job_id);
      }
    } catch (err) {
      console.error('Failed to fetch workspaces:', err);
    }
  };

  useEffect(() => {
    fetchWorkspaces();
  }, []);

  const handleTrainingComplete = (jobId) => {
    fetchWorkspaces().then(() => {
      setActiveJobId(jobId);
      setActiveTab('forecasting');
    });
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Navigation Bar (Scrubbed of branding) */}
      <nav className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between shadow-sm z-10 shrink-0">
        <div className="flex items-center space-x-2">
          {/* Generic Icon, No Brand Name */}
          <div className="w-8 h-8 rounded-lg bg-gray-900 flex items-center justify-center">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
        </div>
        
        <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg">
          <button
            onClick={() => setActiveTab('forecasting')}
            className={`px-5 py-2 rounded-md font-medium transition-all text-sm flex items-center gap-2 ${activeTab === 'forecasting' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'}`}
          >
            <BarChart3 className="w-4 h-4" />
            Forecasting
          </button>
          <button
            onClick={() => setActiveTab('training')}
            className={`px-5 py-2 rounded-md font-medium transition-all text-sm flex items-center gap-2 ${activeTab === 'training' ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'}`}
          >
            <Cpu className="w-4 h-4" />
            Training Pipeline
          </button>
        </div>
      </nav>

      <div className="flex flex-1 overflow-hidden">
        {/* Left Sidebar: Trained Models Switcher */}
        <aside className="w-72 bg-white border-r border-gray-200 overflow-y-auto shrink-0 flex flex-col">
          <div className="p-4 border-b border-gray-100 flex items-center text-sm font-semibold text-gray-600 uppercase tracking-wider">
            <Database className="w-4 h-4 mr-2 text-gray-400" />
            Trained Models
          </div>
          <div className="flex-1 p-3 space-y-2">
            {workspaces.length === 0 ? (
              <div className="text-sm text-gray-400 p-3 text-center">
                No models trained yet. Go to Training Pipeline.
              </div>
            ) : (
              workspaces.map((ws, i) => (
                <button
                  key={ws.job_id}
                  onClick={() => setActiveJobId(ws.job_id)}
                  className={`w-full text-left p-3 rounded-lg border transition-all ${
                    activeJobId === ws.job_id
                      ? 'bg-blue-50 border-blue-200 shadow-sm'
                      : 'bg-white border-transparent hover:border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <div className="flex justify-between items-center mb-1">
                    <span className={`font-semibold text-sm ${activeJobId === ws.job_id ? 'text-blue-700' : 'text-gray-700'}`}>
                      Model Run {workspaces.length - i}
                    </span>
                    {activeJobId === ws.job_id && <ChevronRight className="w-4 h-4 text-blue-500" />}
                  </div>
                  <div className="flex flex-wrap gap-1 mt-2">
                    {ws.channels.map(ch => (
                      <span key={ch} className="px-1.5 py-0.5 bg-gray-100 text-gray-500 rounded text-[10px] font-medium uppercase tracking-wide">
                        {ch}
                      </span>
                    ))}
                  </div>
                  <div className="text-[10px] text-gray-400 mt-2 truncate">
                    {new Date(ws.trained_at).toLocaleString()}
                  </div>
                </button>
              ))
            )}
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto">
          {activeTab === 'forecasting' ? (
            <Dashboard activeJobId={activeJobId} />
          ) : (
            <TrainingPipeline onTrainingComplete={handleTrainingComplete} />
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
