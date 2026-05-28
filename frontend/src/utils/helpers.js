/** Returns a Tailwind colour class based on a 0–100 score */
export const scoreColor = (score) => {
  if (score >= 75) return 'score-high'
  if (score >= 50) return 'score-mid'
  return 'score-low'
}

/** Returns a progress-fill background colour based on score */
export const scoreBg = (score) => {
  if (score >= 75) return 'bg-emerald-500'
  if (score >= 50) return 'bg-amber-400'
  return 'bg-rose-500'
}

/** Capitalise first letter of a string */
export const capitalize = (s = '') =>
  s.charAt(0).toUpperCase() + s.slice(1)

/** Format a date string to readable locale */
export const formatDate = (iso) =>
  new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })

/** Clamp a number between min and max */
export const clamp = (val, min = 0, max = 100) =>
  Math.min(max, Math.max(min, val))

/** Map score 0-100 to one of: Excellent / Good / Average / Weak */
export const scoreLabel = (score) => {
  if (score >= 80) return 'Excellent'
  if (score >= 60) return 'Good'
  if (score >= 40) return 'Average'
  return 'Weak'
}

/** Returns badge class name based on score */
export const scoreBadge = (score) => {
  if (score >= 75) return 'badge-green'
  if (score >= 50) return 'badge-amber'
  return 'badge-red'
}
