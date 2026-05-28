import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { FileText, Briefcase, Zap, Loader2 } from 'lucide-react'
import toast from 'react-hot-toast'
import DragDropUpload from '../components/DragDropUpload'
import { analyzeResume } from '../services/api'

export default function UploadPage() {
  const navigate = useNavigate()
  
  const [file, setFile] = useState(null)
  const [jdTitle, setJdTitle] = useState('')
  const [jdText, setJdText] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const handleAnalyze = async (e) => {
    e.preventDefault()
    if (!file) return toast.error('Please upload a resume first.')
    if (!jdTitle.trim()) return toast.error('Please provide a job title.')
    if (!jdText.trim() || jdText.length < 50) return toast.error('Please provide a valid job description (min 50 chars).')

    try {
      setIsAnalyzing(true)
      const data = await analyzeResume(file, jdTitle, jdText)
      toast.success('Analysis complete!')
      // Navigate to dashboard and pass the analysis payload via state
      navigate('/dashboard', { state: { report: data } })
    } catch (err) {
      toast.error(err.message || 'Failed to analyze resume')
      setIsAnalyzing(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center py-12 px-4 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="w-full max-w-4xl text-center mb-10 animate-fade-in">
        <div className="inline-flex items-center justify-center p-3 bg-brand-100 rounded-2xl mb-5 shadow-sm">
          <Zap className="text-brand-600" size={32} />
        </div>
        <h1 className="text-4xl sm:text-5xl font-display font-bold text-slate-900 tracking-tight mb-4">
          AI Resume Analyzer & ATS Scorer
        </h1>
        <p className="text-lg text-slate-600 max-w-2xl mx-auto">
          Upload your resume and paste the job description. Our advanced ML engine will analyze keyword density, semantic matches, and provide actionable recommendations.
        </p>
      </div>

      {/* Main Card */}
      <div className="w-full max-w-4xl bg-white rounded-3xl shadow-xl border border-slate-100 overflow-hidden animate-slide-up flex flex-col md:flex-row">
        
        {/* Left Column: Upload */}
        <div className="flex-1 p-8 md:p-10 border-b md:border-b-0 md:border-r border-slate-100 bg-slate-50/50">
          <div className="flex items-center gap-2 mb-6 text-slate-800">
            <FileText size={20} className="text-brand-500" />
            <h2 className="text-xl font-semibold">1. Upload Resume</h2>
          </div>
          <DragDropUpload 
            onFile={(f) => setFile(f)} 
            label="Drop your resume here" 
            accept=".pdf,.docx"
          />
          <div className="mt-6 text-sm text-slate-500 bg-white p-4 rounded-xl border border-slate-100 shadow-sm">
            <p className="font-medium text-slate-700 mb-1">Supported Formats:</p>
            <ul className="list-disc pl-5 space-y-1">
              <li>PDF (Recommended)</li>
              <li>DOCX</li>
              <li>Max file size: 5MB</li>
            </ul>
          </div>
        </div>

        {/* Right Column: JD */}
        <div className="flex-1 p-8 md:p-10">
          <div className="flex items-center gap-2 mb-6 text-slate-800">
            <Briefcase size={20} className="text-brand-500" />
            <h2 className="text-xl font-semibold">2. Job Description</h2>
          </div>
          
          <div className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Job Title</label>
              <input
                type="text"
                placeholder="e.g. Senior Software Engineer"
                value={jdTitle}
                onChange={(e) => setJdTitle(e.target.value)}
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition-all"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">Job Details</label>
              <textarea
                rows={8}
                placeholder="Paste the full job description here..."
                value={jdText}
                onChange={(e) => setJdText(e.target.value)}
                className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition-all resize-none"
              />
            </div>
          </div>

          <button
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="w-full mt-8 bg-brand-600 hover:bg-brand-700 text-white font-medium py-3.5 px-6 rounded-xl shadow-lg shadow-brand-500/30 transition-all flex items-center justify-center gap-2 disabled:opacity-70 disabled:cursor-not-allowed group"
          >
            {isAnalyzing ? (
              <>
                <Loader2 size={20} className="animate-spin" />
                Analyzing with AI...
              </>
            ) : (
              <>
                <Zap size={20} className="group-hover:scale-110 transition-transform" />
                Generate ATS Report
              </>
            )}
          </button>
        </div>

      </div>
    </div>
  )
}
