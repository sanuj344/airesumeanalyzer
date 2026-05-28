import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, ScanSearch, Trophy, Clock, Zap
} from 'lucide-react'

const links = [
  { to: '/',        icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/analyze', icon: ScanSearch,      label: 'Analyze Resume' },
  { to: '/rank',    icon: Trophy,          label: 'Rank Candidates' },
  { to: '/history', icon: Clock,           label: 'History' },
]

export default function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 flex flex-col w-60 bg-white border-r border-slate-100 px-4 py-6">
      {/* Logo */}
      <div className="flex items-center gap-2.5 px-1 mb-8">
        <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-brand-600 shadow-elevated">
          <Zap size={18} className="text-white" />
        </div>
        <div>
          <p className="font-display font-bold text-slate-800 text-base leading-none">ResumeAI</p>
          <p className="text-[10px] text-slate-400 mt-0.5 tracking-wide">ATS Scoring System</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex flex-col gap-1 flex-1">
        <p className="section-title px-1">Menu</p>
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) => isActive ? 'nav-item-active' : 'nav-item'}
          >
            <Icon size={17} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="mt-auto px-1">
        <div className="rounded-xl bg-brand-50 border border-brand-100 p-3">
          <p className="text-xs font-semibold text-brand-700 mb-0.5">Pro Tip</p>
          <p className="text-[11px] text-brand-600 leading-relaxed">
            Tailor your resume keywords to each job description for the highest ATS score.
          </p>
        </div>
        <p className="text-[10px] text-slate-300 text-center mt-4">
          © 2025 ResumeAI · v1.0.0
        </p>
      </div>
    </aside>
  )
}
