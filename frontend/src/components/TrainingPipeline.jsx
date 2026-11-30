import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import {
  UploadCloud,
  CheckCircle,
  AlertCircle,
  Rocket,
  Activity,
  FileSpreadsheet,
  X,
  Download,
  Zap,
} from 'lucide-react';

const API_BASE = 'http://localhost:8000/api';

/* ------------------------------------------------------------------ */
/*  Platform config — drives the three upload cards (light theme)       */
/* ------------------------------------------------------------------ */
const PLATFORMS = [
  {
    key: 'bing',
    label: 'Bing Data',
    accent: 'blue',
    borderLeft: 'border-l-blue-500',
    border: 'border-blue-200',
    borderActive: 'border-blue-400',
    text: 'text-blue-600',
    bg: 'bg-blue-50',
    bgLight: 'bg-blue-50/50',
    ring: 'ring-blue-200',
    icon: '🔷',
  },
  {
    key: 'google',
    label: 'Google Data',
    accent: 'amber',
    borderLeft: 'border-l-amber-500',
    border: 'border-amber-200',
    borderActive: 'border-amber-400',
    text: 'text-amber-600',
    bg: 'bg-amber-50',
    bgLight: 'bg-amber-50/50',
    ring: 'ring-amber-200',
    icon: '🟡',
  },
  {
    key: 'meta',
    label: 'Meta Data',
    accent: 'violet',
    borderLeft: 'border-l-violet-500',
    border: 'border-violet-200',
    borderActive: 'border-violet-400',
    text: 'text-violet-600',
    bg: 'bg-violet-50',
    bgLight: 'bg-violet-50/50',
    ring: 'ring-violet-200',
    icon: '🟣',
  },
];

const FileUploadCard = ({ platform, file, onFileSelect, onFileClear, disabled }) => {
  const inputRef = useRef(null);

  return (
    <div
      className={`
        rounded-xl border-l-4 ${platform.borderLeft} bg-white
        border border-gray-200 shadow-sm
        transition-all duration-300
        ${file ? 'shadow-md' : 'hover:shadow-md'}
      `}
    >
      <div
        className={`
          rounded-xl p-6 h-full
          transition-all duration-300
          ${!disabled && !file ? 'cursor-pointer' : ''}
        `}
        onClick={() => !disabled && !file && inputRef.current?.click()}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <span className="text-xl">{platform.icon}</span>
            <h3 className={`font-semibold ${file ? platform.text : 'text-gray-700'}`}>
              {platform.label}
            </h3>
          </div>
          {file && (
            <button
              onClick={(e) => { e.stopPropagation(); onFileClear(); }}
              className="p-1 rounded-md hover:bg-gray-100 text-gray-400 hover:text-gray-600 transition-colors"
              title="Remove file"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>

        {/* Body */}
        {file ? (
          /* ---- File is staged ---- */
          <div className={`rounded-lg p-4 ${platform.bg} border ${platform.border}`}>
            <div className="flex items-center gap-3">
              <FileSpreadsheet className={`w-8 h-8 ${platform.text} flex-shrink-0`} />
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-gray-800 truncate" title={file.name}>
                  {file.name}
                </p>
                <p className="text-xs text-gray-500 mt-0.5">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
              <CheckCircle className="w-5 h-5 text-emerald-500 flex-shrink-0" />
            </div>
          </div>
        ) : (
          /* ---- Empty drop target ---- */
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-gray-400 transition-colors">
            <UploadCloud className="mx-auto h-8 w-8 text-gray-400 mb-2" />
            <p className="text-sm text-gray-500">Click to select file</p>
            <p className="text-xs text-gray-400 mt-1">.csv, .xls, .xlsx</p>
          </div>
        )}

        {/* Hidden native input */}
        <input
          ref={inputRef}
          type="file"
          accept=".csv,.xls,.xlsx"
          className="hidden"
          onChange={(e) => {
            if (e.target.files?.[0]) onFileSelect(e.target.files[0]);
            e.target.value = ''; // reset so re-selecting the same file works
          }}
        />
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/*  Main TrainingPipeline component (light theme)                       */
/* ------------------------------------------------------------------ */
const TrainingPipeline = ({ onTrainingComplete }) => {
  // Per-platform file state
  const [files, setFiles] = useState({ bing: null, google: null, meta: null });

  // Pipeline lifecycle
  const [jobId, setJobId] = useState(null);
  const [status, setStatus] = useState(null);   // Pending | Training | Success | Failed
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  // Derived: ANY file is enough to launch (uploads are optional)
  const anyFileReady = files.bing || files.google || files.meta;
  const isRunning = status === 'Pending' || status === 'Training';

  /* ---- File handlers ---- */
  const setFile = (key, file) => {
    setFiles((prev) => ({ ...prev, [key]: file }));
    // Reset any prior results when user changes files
    setError(null);
    setResults(null);
    setStatus(null);
  };
  const clearFile = (key) => setFile(key, null);

  /* ---- Submit files to the unified endpoint (only non-null files) ---- */
  const handleLaunch = async () => {
    if (!anyFileReady || submitting) return;

    setSubmitting(true);
    setError(null);
    setResults(null);
    setStatus('Pending');
    setProgress(0);

    const formData = new FormData();
    if (files.bing) formData.append('bing_file', files.bing);
    if (files.google) formData.append('google_file', files.google);
    if (files.meta) formData.append('meta_file', files.meta);

    try {
      const res = await axios.post(`${API_BASE}/upload-and-train`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setJobId(res.data.job_id);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'Failed to start the training pipeline.');
      setStatus(null);
    } finally {
      setSubmitting(false);
    }
  };

  /* ---- Poll status endpoint ---- */
  useEffect(() => {
    let interval;

    if (jobId && isRunning) {
      interval = setInterval(async () => {
        try {
          const res = await axios.get(`${API_BASE}/status/${jobId}`);
          setStatus(res.data.status);
          setProgress(res.data.progress ?? 0);

          if (res.data.status === 'Success') {
            setResults(res.data);
            if (onTrainingComplete) onTrainingComplete(jobId);
            clearInterval(interval);
          } else if (res.data.status === 'Failed') {
            setError(res.data.error || 'Training failed.');
            clearInterval(interval);
          }
        } catch (err) {
          console.error('Polling error:', err);
        }
      }, 1500);
    }

    return () => clearInterval(interval);
  }, [jobId, isRunning]);

  /* ---- Download report ---- */
  const handleDownloadReport = () => {
    if (!results?.metrics) return;
    const r2Pct = (results.metrics.accuracy * 100).toFixed(2);
    const report = [
      '═══════════════════════════════════════════',
      ' Training Report',
      '═══════════════════════════════════════════',
      '',
      `  Model Accuracy (R² Score):  ${r2Pct}%`,
      `  Model Type:                 ${results.model_type ?? 'N/A'}`,
      `  Total Rows Processed:       ${results.total_rows?.toLocaleString() ?? 'N/A'}`,
      `  Channels Trained:           ${results.channels_trained?.join(', ') ?? 'N/A'}`,
      '',
      '═══════════════════════════════════════════',
    ].join('\n');

    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'training_report.txt';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  /* ---- Count staged files for helper text ---- */
  const stagedCount = [files.bing, files.google, files.meta].filter(Boolean).length;

  /* ---- Render ---- */
  return (
    <div className="p-6 md:p-8 space-y-8 bg-gray-50 min-h-screen text-gray-900">
      {/* Page heading */}
      <div className="animate-fade-in-up">
        <h1 className="text-3xl font-bold text-gray-900">
          Training Pipeline
        </h1>
        <p className="text-gray-500 mt-1">
          Upload your Bing, Google, and Meta marketing datasets to train the forecasting engine.
        </p>
      </div>

      {/* ============================================================ */}
      {/*  FILE UPLOAD SECTION — three platform cards                   */}
      {/* ============================================================ */}
      <section className="space-y-6 animate-fade-in-up">
        <h2 className="text-lg font-semibold text-gray-800 flex items-center gap-2">
          <UploadCloud className="w-5 h-5 text-gray-500" />
          Data Ingestion
          {stagedCount > 0 && (
            <span className="ml-2 text-xs font-medium px-2 py-0.5 bg-indigo-50 text-indigo-600 rounded-full border border-indigo-100">
              {stagedCount}/3 files staged
            </span>
          )}
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {PLATFORMS.map((p) => (
            <FileUploadCard
              key={p.key}
              platform={p}
              file={files[p.key]}
              onFileSelect={(f) => setFile(p.key, f)}
              onFileClear={() => clearFile(p.key)}
              disabled={isRunning}
            />
          ))}
        </div>

        {/* Launch button */}
        <button
          onClick={handleLaunch}
          disabled={!anyFileReady || isRunning || submitting}
          className={`
            w-full md:w-auto px-8 py-3.5 rounded-xl font-bold text-sm tracking-wide
            transition-all duration-300 flex items-center justify-center gap-2.5
            shadow-sm
            ${
              anyFileReady && !isRunning && !submitting
                ? 'bg-indigo-600 hover:bg-indigo-700 text-white shadow-indigo-200 hover:shadow-indigo-300 hover:shadow-lg hover:scale-[1.02] active:scale-[0.98]'
                : 'bg-gray-200 text-gray-400 cursor-not-allowed shadow-none'
            }
          `}
        >
          <Rocket className="w-5 h-5" />
          {submitting
            ? 'Uploading…'
            : isRunning
              ? 'Pipeline Running…'
              : 'Launch Training Pipeline'}
        </button>
      </section>

      {/* ============================================================ */}
      {/*  ERROR BANNER                                                */}
      {/* ============================================================ */}
      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 flex items-start gap-3 animate-fade-in-up">
          <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0 text-red-500" />
          <p className="text-sm">{error}</p>
        </div>
      )}

      {/* ============================================================ */}
      {/*  PROGRESS INDICATOR                                          */}
      {/* ============================================================ */}
      {isRunning && (
        <section className="bg-white border border-gray-200 rounded-2xl p-10 text-center space-y-6 shadow-sm animate-fade-in-up">
          <div className="w-14 h-14 mx-auto bg-indigo-50 rounded-2xl flex items-center justify-center">
            <Activity className="w-8 h-8 text-indigo-600 animate-bounce" />
          </div>
          <h3 className="text-2xl font-semibold text-indigo-600 animate-pulse">
            Training Engine Active
          </h3>

          {/* Progress bar */}
          <div className="w-full max-w-lg mx-auto">
            <div className="flex justify-between text-xs text-gray-500 mb-2">
              <span>Progress</span>
              <span className="font-semibold text-indigo-600">{progress}%</span>
            </div>
            <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden shadow-inner">
              <div
                className="bg-gradient-to-r from-indigo-500 to-indigo-600 h-3 rounded-full transition-all duration-500 ease-out"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>

          <p className="text-gray-500 text-sm">
            Extracting features · Fitting models · Evaluating accuracy…
          </p>
        </section>
      )}

      {/* ============================================================ */}
      {/*  RESULTS — single R² KPI                                     */}
      {/* ============================================================ */}
      {results && status === 'Success' && (
        <section className="space-y-6 animate-fade-in-up">
          {/* Success banner */}
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between bg-emerald-50 border border-emerald-200 p-6 rounded-2xl shadow-sm">
            <div className="flex items-center gap-4 mb-4 sm:mb-0">
              <div className="p-2 rounded-xl bg-emerald-100">
                <CheckCircle className="w-8 h-8 text-emerald-600" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-emerald-700">
                  Training Complete
                </h2>
                <p className="text-emerald-600/70 text-sm mt-0.5">
                  {results.channels_trained?.length ?? 3} channels validated via 80/20 chronological split
                </p>
              </div>
            </div>
            <button
              onClick={handleDownloadReport}
              className="flex items-center gap-2 px-5 py-2.5 bg-white hover:bg-gray-50 text-gray-700 rounded-xl text-sm font-medium border border-gray-300 transition-colors shadow-sm"
            >
              <Download className="w-4 h-4" />
              Download Report
            </button>
          </div>

          {/* R² KPI card */}
          <div className="bg-white border border-gray-200 rounded-2xl p-8 shadow-sm relative overflow-hidden group hover:shadow-md transition-shadow">
            {/* Decorative glow */}
            <div className="absolute -top-24 -right-24 w-64 h-64 bg-indigo-100/50 rounded-full blur-3xl group-hover:bg-indigo-100 transition-colors duration-700" />

            <div className="relative flex flex-col md:flex-row items-center gap-8">
              {/* Icon badge */}
              <div className="p-5 rounded-2xl bg-indigo-50 border border-indigo-100">
                <Zap className="w-10 h-10 text-indigo-600" />
              </div>

              {/* Metric */}
              <div className="text-center md:text-left flex-1">
                <p className="text-gray-500 text-sm font-medium tracking-wide uppercase mb-2">
                  Model Accuracy (R² Score)
                </p>
                <h3 className="text-5xl md:text-6xl font-extrabold text-gray-900 tabular-nums">
                  {(results.metrics.accuracy * 100).toFixed(2)}
                  <span className="text-3xl text-indigo-600 ml-1">%</span>
                </h3>
              </div>

              {/* Meta info chips */}
              <div className="flex flex-wrap gap-2 justify-center md:justify-end">
                {results.model_type && (
                  <span className="px-3 py-1.5 bg-gray-50 text-gray-600 rounded-lg text-xs font-medium border border-gray-200">
                    {results.model_type === 'prophet' ? 'Prophet' : 'Quantile Regression'}
                  </span>
                )}
                {results.total_rows && (
                  <span className="px-3 py-1.5 bg-gray-50 text-gray-600 rounded-lg text-xs font-medium border border-gray-200">
                    {results.total_rows.toLocaleString()} rows
                  </span>
                )}
                {results.channels_trained && (
                  <span className="px-3 py-1.5 bg-gray-50 text-gray-600 rounded-lg text-xs font-medium border border-gray-200">
                    {results.channels_trained.join(' · ')}
                  </span>
                )}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* ============================================================ */}
      {/*  EMPTY STATE                                                 */}
      {/* ============================================================ */}
      {!results && !isRunning && !error && (
        <div className="bg-white border border-gray-200 border-dashed rounded-2xl min-h-[300px] flex flex-col items-center justify-center text-gray-400 gap-3 p-8 animate-fade-in-up">
          <div className="w-12 h-12 bg-gray-100 rounded-xl flex items-center justify-center">
            <Activity className="w-6 h-6 text-gray-400" />
          </div>
          <p className="text-center max-w-md text-gray-500">
            Upload your Bing, Google, and Meta datasets above, then launch the pipeline to train
            the forecasting model and view validation metrics.
          </p>
          <p className="text-xs text-gray-400">Any combination of 1–3 files is supported</p>
        </div>
      )}
    </div>
  );
};

export default TrainingPipeline;
