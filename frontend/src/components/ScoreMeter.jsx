import { clamp, scoreBg, scoreColor, scoreLabel } from '../utils/helpers'

/**
 * Circular SVG gauge with animated fill and centre score.
 */
export default function ScoreMeter({ score = 0, size = 160, strokeWidth = 12 }) {
  const s       = clamp(score)
  const radius  = (size - strokeWidth) / 2
  const circ    = 2 * Math.PI * radius
  const offset  = circ - (s / 100) * circ

  const colourClass = scoreColor(s)
  const strokeColour =
    s >= 75 ? '#10b981' : s >= 50 ? '#f59e0b' : '#f43f5e'

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative" style={{ width: size, height: size }}>
        {/* Track */}
        <svg width={size} height={size} className="-rotate-90">
          <circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none" stroke="#f1f5f9"
            strokeWidth={strokeWidth}
          />
          {/* Fill */}
          <circle
            cx={size / 2} cy={size / 2} r={radius}
            fill="none" stroke={strokeColour}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circ}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 1s ease' }}
          />
        </svg>

        {/* Centre label */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`font-display font-bold text-3xl leading-none ${colourClass}`}>
            {Math.round(s)}
          </span>
          <span className="text-xs text-slate-400 mt-1">/ 100</span>
        </div>
      </div>

      {/* Label below gauge */}
      <div className="text-center">
        <p className="text-sm font-semibold text-slate-700">ATS Score</p>
        <p className={`text-xs font-medium mt-0.5 ${colourClass}`}>{scoreLabel(s)}</p>
      </div>
    </div>
  )
}
