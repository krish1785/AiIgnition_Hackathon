import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';
import { Activity, DollarSign, TrendingUp, AlertTriangle, Sparkles } from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

const Dashboard = ({ activeJobId }) => {
  const [horizon, setHorizon] = useState(30);
  const [modifiers, setModifiers] = useState({ google: 0, meta: 0, bing: 0 });
  const [metrics, setMetrics] = useState(null);
  const [insights, setInsights] = useState('');
  const [loading, setLoading] = useState(false);
  const [insightsLoading, setInsightsLoading] = useState(false);

  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      fetchForecast();
    }, 500);
    return () => clearTimeout(delayDebounceFn);
  }, [horizon, modifiers, activeJobId]);

  const fetchForecast = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/forecast`, {
        horizon_days: horizon,
        budget_modifiers: modifiers,
        job_id: activeJobId
      });
      if (response.data.error) {
        console.error(response.data.error);
        setLoading(false);
        return;
      }
      setMetrics(response.data);
      fetchInsights(response.data);
    } catch (err) {
      console.error('Failed to fetch forecast:', err);
    }
    setLoading(false);
  };

  const fetchInsights = async (forecastData) => {
    setInsightsLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/interpret`, {
        payload: { horizon_days: horizon, metrics: forecastData }
      });
      setInsights(response.data.markdown);
    } catch (err) {
      console.error('Failed to fetch insights:', err);
      setInsights('Failed to load AI insights.');
    }
    setInsightsLoading(false);
  };

  const handleModifierChange = (channel, value) => {
    setModifiers(prev => ({ ...prev, [channel]: parseInt(value) }));
  };

  let combinedCurve = [];
  let totalRevenue = 0;
  let totalSpend = 0;
  let medianRevenue = 0;
  let lowerBoundRevenue = 0;
  let activeChannels = [];

  if (metrics && Object.keys(metrics).length > 0) {
    activeChannels = Object.keys(metrics);

    for (const ch of activeChannels) {
      totalRevenue += metrics[ch].median_revenue;
      totalSpend += metrics[ch].future_spend;
      lowerBoundRevenue += metrics[ch].lower_bound_revenue;
    }

    medianRevenue = totalRevenue;
    const aggregateStd = Math.sqrt(
      activeChannels.reduce((sum, ch) => sum + Math.pow(metrics[ch].implied_std, 2), 0)
    ) || 1;

    const xMin = medianRevenue - 3*aggregateStd;
    const xMax = medianRevenue + 3*aggregateStd;
    const step = (xMax - xMin)/50;
    
    for (let i = 0; i <= 50; i++) {
      const x = xMin + i*step;
      const relativeLikelihood = Math.exp(-0.5 * Math.pow((x - medianRevenue) / aggregateStd, 2));
      combinedCurve.push({ revenue: x, probability: Number((relativeLikelihood * 100).toFixed(2)) });
    }
  }

  const blendedRoas = totalSpend>0?(totalRevenue/totalSpend).toFixed(2):'0.00';
  const formatCurrency = (val) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(val);

  const CHANNEL_COLORS = {
    google: 'text-amber-600',
    meta: 'text-violet-600',
    bing: 'text-blue-600',
  };

  return (
    <div className="p-8 space-y-6 bg-gray-50 min-h-screen text-gray-900">
      {/* Header Controls */}
      <div className="flex justify-end items-center">
        <div className="mt-4 md:mt-0 flex items-center space-x-1 bg-gray-100 p-1 rounded-lg">
          {[30, 60, 90].map(h => (
            <button
              key={h}
              onClick={() => setHorizon(h)}
              className={`px-4 py-2 rounded-md font-medium transition-colors text-sm ${horizon === h ? 'bg-white text-indigo-600 shadow-sm' : 'text-gray-500 hover:bg-white/60'}`}
            >
              {h} Days
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Left Column: Controls */}
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
            <h2 className="text-lg font-semibold mb-6 flex items-center text-gray-800">
              <Activity className="mr-2 text-indigo-500 w-5 h-5" /> Budget Modifiers
            </h2>

            {activeChannels.length > 0 ? activeChannels.map(channel => (
              <div key={channel} className="mb-6">
                <div className="flex justify-between mb-2">
                  <label className="capitalize font-medium text-gray-600 text-sm">{channel}</label>
                  <span className="text-indigo-600 font-mono text-sm font-semibold">{modifiers[channel] > 0 ? '+' : ''}{modifiers[channel]}%</span>
                </div>
                <input
                  type="range"
                  min="-50"
                  max="100"
                  value={modifiers[channel]}
                  onChange={(e) => handleModifierChange(channel, e.target.value)}
                  className="w-full"
                />
              </div>
            )) : ['google', 'meta', 'bing'].map(channel => (
              <div key={channel} className="mb-6">
                <div className="flex justify-between mb-2">
                  <label className="capitalize font-medium text-gray-600 text-sm">{channel}</label>
                  <span className="text-indigo-600 font-mono text-sm font-semibold">{modifiers[channel] > 0 ? '+' : ''}{modifiers[channel]}%</span>
                </div>
                <input
                  type="range"
                  min="-50"
                  max="100"
                  value={modifiers[channel]}
                  onChange={(e) => handleModifierChange(channel, e.target.value)}
                  className="w-full"
                />
              </div>
            ))}
          </div>

          {/* Channel Contributions */}
          {metrics && activeChannels.length > 0 && (
            <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
              <h2 className="text-sm font-semibold mb-4 text-gray-500 uppercase tracking-wide">Channel Contributions</h2>
              <div className="space-y-3">
                {activeChannels.map(ch => (
                  <div key={ch} className="flex justify-between items-center bg-gray-50 p-3 rounded-xl">
                    <span className={`capitalize font-medium text-sm ${CHANNEL_COLORS[ch] || 'text-gray-600'}`}>{ch}</span>
                    <span className="font-semibold text-gray-900">{formatCurrency(metrics[ch]?.median_revenue || 0)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Column: Analytics & Charts */}
        <div className="lg:col-span-3 space-y-8">

          {/* Top KPI Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white p-6 rounded-2xl border border-gray-200 flex items-center shadow-sm group hover:shadow-md transition-shadow">
              <DollarSign className="w-12 h-12 text-emerald-600 bg-emerald-50 p-2.5 rounded-xl mr-4 flex-shrink-0" />
              <div>
                <p className="text-gray-500 text-sm font-medium">Expected Blended Revenue</p>
                <h3 className="text-3xl font-bold text-gray-900">{loading ? '...' : formatCurrency(totalRevenue)}</h3>
              </div>
            </div>

            <div className="bg-white p-6 rounded-2xl border border-gray-200 flex items-center shadow-sm group hover:shadow-md transition-shadow">
              <TrendingUp className="w-12 h-12 text-indigo-600 bg-indigo-50 p-2.5 rounded-xl mr-4 flex-shrink-0" />
              <div>
                <p className="text-gray-500 text-sm font-medium">Blended ROAS</p>
                <h3 className="text-3xl font-bold text-gray-900">{loading ? '...' : blendedRoas}x</h3>
              </div>
            </div>

            <div className="bg-white p-6 rounded-2xl border border-gray-200 flex items-center shadow-sm group hover:shadow-md transition-shadow">
              <AlertTriangle className="w-12 h-12 text-rose-500 bg-rose-50 p-2.5 rounded-xl mr-4 flex-shrink-0" />
              <div>
                <p className="text-gray-500 text-sm font-medium">10% Risk Floor</p>
                <h3 className="text-3xl font-bold text-gray-900">{loading ? '...' : formatCurrency(lowerBoundRevenue)}</h3>
              </div>
            </div>
          </div>

          {/* Chart */}
          <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
            <h2 className="text-lg font-semibold mb-6 flex items-center text-gray-800">
              <Activity className="mr-2 text-indigo-500 w-5 h-5" /> Probabilistic Revenue Distribution
            </h2>
            <div className="h-80 w-full">
              {combinedCurve.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={combinedCurve} margin={{ top: 20, right: 30, left: 20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorProb" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#4F46E5" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#4F46E5" stopOpacity={0.02}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                    <XAxis
                      dataKey="revenue"
                      tickFormatter={(tick) => `$${(tick/1000).toFixed(0)}k`}
                      stroke="#94A3B8"
                      tick={{fill: '#64748B', fontSize: 12}}
                    />
                    <YAxis hide={true} />
                    <Tooltip
                      formatter={(val) => val.toFixed(2)}
                      labelFormatter={(label) => formatCurrency(label)}
                      contentStyle={{backgroundColor: '#ffffff', border: '1px solid #E2E8F0', borderRadius: '12px', color: '#1E293B', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.07)'}}
                      itemStyle={{color: '#4F46E5'}}
                    />
                    <Area
                      type="monotone"
                      dataKey="probability"
                      stroke="#4F46E5"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#colorProb)"
                    />
                    <ReferenceLine x={medianRevenue} stroke="#4F46E5" strokeDasharray="3 3" label={{ position: 'top', value: '50% Median', fill: '#4F46E5', fontSize: 12 }} />
                    <ReferenceLine x={lowerBoundRevenue} stroke="#E11D48" strokeDasharray="3 3" label={{ position: 'top', value: '10% Floor', fill: '#E11D48', fontSize: 12 }} />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="w-full h-full flex items-center justify-center text-gray-400">
                  {loading ? 'Computing Distribution...' : 'Awaiting Model Output...'}
                </div>
              )}
            </div>
          </div>

          {/* AI Insights */}
          <div className="bg-white p-6 rounded-2xl border border-gray-200 shadow-sm">
            <h2 className="text-lg font-semibold mb-6 flex items-center text-gray-800">
              <Sparkles className="w-5 h-5 mr-2 text-indigo-500" />
              Operational Strategy & Insights
            </h2>
            <div className="prose prose-gray max-w-none text-gray-700">
              {insightsLoading ? (
                <div className="space-y-4 animate-pulse">
                  <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                  <div className="h-4 bg-gray-200 rounded w-full"></div>
                  <div className="h-4 bg-gray-200 rounded w-5/6"></div>
                  <div className="h-4 bg-gray-100 rounded w-1/2 mt-6"></div>
                  <div className="h-4 bg-gray-200 rounded w-full"></div>
                </div>
              ) : insights ? (
                <ReactMarkdown>{insights}</ReactMarkdown>
              ) : (
                <p className="text-gray-400 italic">Adjust sliders to generate forecast and AI insights.</p>
              )}
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

export default Dashboard;
