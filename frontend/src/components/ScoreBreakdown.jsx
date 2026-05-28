import { scoreBg, scoreColor, clamp } from '../utils/helpers'

/**
 * Four sub-score bars: Semantic, Skills, Experience, Impact
 */
export default function ScoreBreakdown({ breakdown = {} }) {
  const items = [
    { key: 'semantic',   label: 'Semantic Match',   weight: '40%', value: breakdown.semantic   ?? 0 },
    { key: 'skills',     label: 'Skills Match',     weight: '40%', value: breakdown.skills     ?? 0 },
    { key: 'experience', label: 'Structure Score',  weight: '10%', value: breakdown.experience ?? 0 },
    { key: 'impact',     label: 'Impact Score',     weight: '10%', value: breakdown.impact     ?? 0 },
  ]

  return (
    <div className="flex flex-col gap-4">
      {items.map(({ key, label, weight, value }) => {
        const v = clamp(value)
        return (
          <div key={key}>
            <div className="flex justify-between items-center mb-1.5">
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-slate-700">{label}</span>
                <span className="badge badge-indigo text-[10px]">{weight}</span>
              </div>
              <span className={`text-sm font-bold ${scoreColor(v)}`}>
                {Math.round(v)}%
              </span>
            </div>
            <div className="progress-track">
              <div
                className={`progress-fill ${scoreBg(v)}`}
                style={{ width: `${v}%` }}
              />
            </div>
          </div>
        )
      })}
    </div>
  )
}
