import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
})

/**
 * Analyze a single resume against a job description.
 * @param {File} file - PDF or DOCX file
 * @param {string} jdTitle - Job title
 * @param {string} jdText  - Raw job description text
 */
export const analyzeResume = async (file, jdTitle, jdText) => {
  const form = new FormData()
  form.append('file', file)
  form.append('jd_title', jdTitle)
  form.append('jd_text', jdText)

  const { data } = await api.post('/analyze', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

/**
 * Rank multiple resumes against one job description.
 * @param {File[]} files  - Array of PDF/DOCX files
 * @param {string} jdTitle
 * @param {string} jdText
 */
export const rankResumes = async (files, jdTitle, jdText) => {
  const form = new FormData()
  files.forEach((f) => form.append('files', f))
  form.append('jd_title', jdTitle)
  form.append('jd_text', jdText)

  const { data } = await api.post('/analyze/rank', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

/** Fetch full analysis history */
export const getHistory = async () => {
  const { data } = await api.get('/history')
  return data
}

/** Fetch single history record by ID */
export const getHistoryById = async (id) => {
  const { data } = await api.get(`/history/${id}`)
  return data
}

/** Delete a history record */
export const deleteHistory = async (id) => {
  const { data } = await api.delete(`/history/${id}`)
  return data
}

export default api
