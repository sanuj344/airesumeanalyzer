import { CheckCircle2, XCircle, PlusCircle } from 'lucide-react'
import { capitalize } from '../utils/helpers'

export default function SkillsComparison({ matched = [], missing = [] }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
      {/* Matched */}
      <div>
        <div className="flex items-center gap-2 mb-3">
          <CheckCircle2 size={15} className="text-emerald-500" />
          <p className="text-sm font-semibold text-slate-700">
            Matched Skills
            <span className="ml-2 badge badge-green">{matched.length}</span>
          </p>
        </div>
        {matched.length === 0 ? (
          <p className="text-xs text-slate-400 italic">No matched skills found.</p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {matched.map((s) => (
              <span key={s} className="badge badge-green text-xs">
                <CheckCircle2 size={10} />
                {capitalize(s)}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Missing */}
      <div>
        <div className="flex items-center gap-2 mb-3">
          <XCircle size={15} className="text-rose-500" />
          <p className="text-sm font-semibold text-slate-700">
            Missing Skills
            <span className="ml-2 badge badge-red">{missing.length}</span>
          </p>
        </div>
        {missing.length === 0 ? (
          <p className="text-xs text-slate-400 italic">🎉 No missing skills!</p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {missing.map((s) => (
              <span key={s} className="badge badge-red text-xs">
                <PlusCircle size={10} />
                {capitalize(s)}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
