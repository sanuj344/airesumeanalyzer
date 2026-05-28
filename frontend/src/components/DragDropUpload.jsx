import { useCallback, useState } from 'react'
import { UploadCloud, CheckCircle2, XCircle, FileText } from 'lucide-react'

/**
 * Drag-and-drop file upload component.
 * Props:
 *   onFile(file)   – callback when a valid file is selected
 *   accept         – comma-separated MIME types / extensions (default: PDF & DOCX)
 *   label          – heading text
 *   multiple       – allow multiple files (default false)
 */
export default function DragDropUpload({
  onFile,
  onFiles,
  accept = '.pdf,.docx',
  label = 'Upload Resume',
  multiple = false,
}) {
  const [isDragging, setIsDragging] = useState(false)
  const [files, setFiles]           = useState([])
  const [error, setError]           = useState('')

  const ALLOWED = [
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  ]

  const validate = (f) => ALLOWED.includes(f.type) || f.name.match(/\.(pdf|docx)$/i)

  const handleFiles = useCallback((incoming) => {
    setError('')
    const valid = Array.from(incoming).filter(validate)
    if (!valid.length) {
      setError('Only PDF and DOCX files are supported.')
      return
    }
    if (!multiple) {
      setFiles([valid[0]])
      onFile?.(valid[0])
    } else {
      setFiles(valid)
      onFiles?.(valid)
    }
  }, [multiple, onFile, onFiles])

  const onDrop = (e) => {
    e.preventDefault(); setIsDragging(false)
    handleFiles(e.dataTransfer.files)
  }

  const onInputChange = (e) => handleFiles(e.target.files)

  const removeFile = (idx) => {
    const next = files.filter((_, i) => i !== idx)
    setFiles(next)
    if (!multiple) { onFile?.(null) } else { onFiles?.(next) }
  }

  return (
    <div className="flex flex-col gap-3">
      <label
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        className={`relative flex flex-col items-center justify-center gap-3 rounded-2xl border-2 border-dashed
          p-8 cursor-pointer transition-all duration-200 select-none
          ${isDragging
            ? 'border-brand-400 bg-brand-50 scale-[1.01]'
            : files.length
              ? 'border-emerald-300 bg-emerald-50'
              : 'border-slate-200 bg-slate-50 hover:border-brand-300 hover:bg-brand-50/50'
          }`}
      >
        <input
          type="file"
          accept={accept}
          multiple={multiple}
          className="absolute inset-0 opacity-0 cursor-pointer"
          onChange={onInputChange}
        />

        {files.length ? (
          <CheckCircle2 size={36} className="text-emerald-500" />
        ) : (
          <UploadCloud size={36} className={isDragging ? 'text-brand-500' : 'text-slate-300'} />
        )}

        <div className="text-center">
          <p className={`text-sm font-semibold ${files.length ? 'text-emerald-600' : 'text-slate-600'}`}>
            {files.length
              ? `${files.length} file${files.length > 1 ? 's' : ''} selected`
              : isDragging ? 'Drop it here!' : label}
          </p>
          <p className="text-xs text-slate-400 mt-0.5">
            {files.length ? 'Click to change' : 'Drag & drop or click to browse · PDF, DOCX'}
          </p>
        </div>
      </label>

      {/* File list */}
      {files.length > 0 && (
        <ul className="flex flex-col gap-2">
          {files.map((f, idx) => (
            <li key={idx} className="flex items-center gap-2.5 px-3 py-2 rounded-xl bg-white border border-slate-100 shadow-card">
              <FileText size={15} className="text-brand-400 flex-shrink-0" />
              <span className="text-xs text-slate-700 truncate flex-1">{f.name}</span>
              <span className="text-[10px] text-slate-400 flex-shrink-0">
                {(f.size / 1024).toFixed(0)} KB
              </span>
              <button onClick={() => removeFile(idx)} className="text-slate-300 hover:text-rose-400 transition-colors">
                <XCircle size={14} />
              </button>
            </li>
          ))}
        </ul>
      )}

      {error && (
        <p className="flex items-center gap-1.5 text-xs text-rose-500">
          <XCircle size={13} /> {error}
        </p>
      )}
    </div>
  )
}
