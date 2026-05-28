import { useLocation, useNavigate, Navigate } from 'react-router-dom'
import { ArrowLeft, Sparkles, CheckCircle2, AlertTriangle, Lightbulb } from 'lucide-react'
import ScoreMeter from '../components/ScoreMeter'
import ScoreBreakdown from '../components/ScoreBreakdown'
import SkillsComparison from '../components/SkillsComparison'
import RecommendationsList from '../components/RecommendationsList'

export default function Dashboard() {
  const location = useLocation()
  const navigate = useNavigate()
  
  const report = location.state?.report

  // If accessed directly without data, redirect to upload
  if (!report) {
    return <Navigate to="/" replace />
  }

  const {
    overall_score,
    score_breakdown,
    matched_skills,
    missing_skills,
    recommendations,
    ai_summary
  } = report

  return (
    <div className="min-h-screen bg-slate-50 pb-20">
      {/* Header Bar */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button 
              onClick={() => navigate('/')}
              className="p-2 hover:bg-slate-100 rounded-full text-slate-500 transition-colors"
            >
              <ArrowLeft size={20} />
            </button>
            <h1 className="text-xl font-display font-bold text-slate-800">Analysis Report</h1>
          </div>
          <div className="flex items-center gap-2 bg-brand-50 text-brand-700 px-3 py-1.5 rounded-full text-sm font-medium border border-brand-100">
            <Sparkles size={16} className="text-brand-500" />
            AI Generated
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 mt-8 space-y-6 animate-fade-in">
        
        {/* Top Summary Card (AI-Powered Summary) */}
        <div className="bg-white rounded-3xl p-6 md:p-8 shadow-sm border border-slate-200 flex flex-col md:flex-row gap-8">
          
          {/* Left: Overall Score */}
          <div className="flex-shrink-0 flex flex-col items-center justify-center md:w-64 md:border-r border-slate-100 pb-6 md:pb-0 md:pr-8">
            <ScoreMeter score={overall_score} size={180} strokeWidth={14} />
          </div>

          {/* Right: AI Evaluation */}
          <div className="flex-1 space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-slate-800 mb-2 flex items-center gap-2">
                <Sparkles size={18} className="text-brand-500" /> 
                AI Evaluation Summary
              </h2>
              <p className="text-slate-600 leading-relaxed text-sm">
                {ai_summary?.evaluation || "Evaluation completed."}
              </p>
            </div>
            
            <div className="grid md:grid-cols-2 gap-6">
              {/* Strengths */}
              <div className="bg-emerald-50/50 border border-emerald-100 rounded-2xl p-4">
                <h3 className="text-sm font-semibold text-emerald-800 mb-3 flex items-center gap-1.5">
                  <CheckCircle2 size={16} /> Strengths
                </h3>
                <ul className="space-y-2">
                  {ai_summary?.strengths?.map((s, i) => (
                    <li key={i} className="text-xs text-emerald-700 leading-snug flex items-start gap-1.5">
                      <span className="mt-0.5">•</span> <span>{s}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Weaknesses */}
              <div className="bg-rose-50/50 border border-rose-100 rounded-2xl p-4">
                <h3 className="text-sm font-semibold text-rose-800 mb-3 flex items-center gap-1.5">
                  <AlertTriangle size={16} /> Areas for Improvement
                </h3>
                <ul className="space-y-2">
                  {ai_summary?.weaknesses?.map((w, i) => (
                    <li key={i} className="text-xs text-rose-700 leading-snug flex items-start gap-1.5">
                      <span className="mt-0.5">•</span> <span>{w}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </div>

        {/* Two Column Layout for Details */}
        <div className="grid md:grid-cols-3 gap-6">
          
          {/* Left Col: Score Breakdown & Skills */}
          <div className="md:col-span-2 space-y-6">
            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-200">
              <h2 className="text-lg font-semibold text-slate-800 mb-5">Score Breakdown</h2>
              <ScoreBreakdown breakdown={score_breakdown} />
            </div>

            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-200">
              <h2 className="text-lg font-semibold text-slate-800 mb-5">Skill Match Analysis</h2>
              <SkillsComparison matched={matched_skills} missing={missing_skills} />
            </div>
          </div>

          {/* Right Col: Recommendations */}
          <div className="space-y-6">
            <div className="bg-gradient-to-b from-brand-50 to-white rounded-3xl p-6 shadow-sm border border-brand-100 h-full">
              <h2 className="text-lg font-semibold text-brand-900 mb-5 flex items-center gap-2">
                <Lightbulb size={20} className="text-brand-500" />
                Action Plan
              </h2>
              <RecommendationsList recommendations={recommendations} />
            </div>
          </div>

        </div>

      </div>
    </div>
  )
}
