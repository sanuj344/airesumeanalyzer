import { Lightbulb } from 'lucide-react'

export default function RecommendationsList({ recommendations = [] }) {
  if (!recommendations.length)
    return <p className="text-xs text-slate-400 italic">No recommendations at this time.</p>

  return (
    <ul className="flex flex-col gap-3">
      {recommendations.map((rec, i) => (
        <li key={i} className="flex gap-3 p-3 rounded-xl bg-amber-50 border border-amber-100 animate-slide-up"
            style={{ animationDelay: `${i * 60}ms` }}>
          <Lightbulb size={15} className="text-amber-500 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-amber-800 leading-relaxed">{rec}</p>
        </li>
      ))}
    </ul>
  )
}
