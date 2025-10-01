import React, { useEffect, useRef, useState } from 'react'

const API_BASE = 'http://localhost:8000'

export default function App() {
  const [token, setToken] = useState<string>('')
  const [userId, setUserId] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<{ role: 'user'|'assistant', content: string }[]>([])
  const [status, setStatus] = useState('')
  const [transcript, setTranscript] = useState('')
  const [lastAssistant, setLastAssistant] = useState('')
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const [recording, setRecording] = useState(false)

  async function auth(path: 'register'|'login') {
    setStatus('Authenticating...')
    const r = await fetch(`${API_BASE}/api/auth/${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId, password })
    })
    const d = await r.json()
    if (r.ok) {
      setToken(d.access_token)
      setStatus('Authenticated')
    } else {
      setStatus(`Auth error: ${d.detail}`)
    }
  }

  async function sendMessage() {
    if (!token) { setStatus('Please login first'); return }
    if (message.length > 60) { setStatus('Input must be 60 characters or fewer.'); return }
    setMessages(m => [...m, { role: 'user', content: message }])
    setMessage('')
    const r = await fetch(`${API_BASE}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ message })
    })
    const d = await r.json()
    if (r.ok) {
      setMessages(m => [...m, { role: 'assistant', content: d.message }])
      setLastAssistant(d.message)
    } else {
      setMessages(m => [...m, { role: 'assistant', content: `Error: ${d.detail}` }])
    }
  }

  async function uploadPdf(file: File) {
    if (!token) { setStatus('Please login first'); return }
    const form = new FormData()
    form.append('file', file)
    setStatus('Uploading...')
    const r = await fetch(`${API_BASE}/api/documents/upload`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
      body: form
    })
    const d = await r.json()
    if (r.ok) setStatus(`${d.message} (${d.words} words)`) 
    else setStatus(`Upload error: ${d.detail || d.message}`)
  }

  async function startRecording() {
    if (!token) { setStatus('Please login first'); return }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const mr = new MediaRecorder(stream)
    const chunks: BlobPart[] = []
    mr.ondataavailable = e => chunks.push(e.data)
    mr.onstop = async () => {
      const blob = new Blob(chunks, { type: 'audio/webm' })
      const form = new FormData()
      form.append('file', blob, 'audio.webm')
      const r = await fetch(`${API_BASE}/api/voice/transcribe`, { method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: form })
      const d = await r.json()
      if (r.ok) {
        setTranscript(d.transcript)
        setMessages(m => [...m, { role: 'assistant', content: d.response_text }])
        setLastAssistant(d.response_text)
      } else setStatus(`Voice error: ${d.detail}`)
    }
    mediaRecorderRef.current = mr
    mr.start()
    setRecording(true)
  }

  function stopRecording() {
    mediaRecorderRef.current?.stop()
    setRecording(false)
  }

  async function speakLast() {
    if (!token || !lastAssistant) return
    const r = await fetch(`${API_BASE}/api/voice/speak`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ text: lastAssistant })
    })
    const d = await r.json()
    if (r.ok && d.audio_base64) {
      const audio = new Audio(`data:audio/wav;base64,${d.audio_base64}`)
      audio.play()
    }
  }

  async function downloadLastPdf() {
    if (!token || !lastAssistant) return
    const r = await fetch(`${API_BASE}/api/chat/response-pdf`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ text: lastAssistant })
    })
    if (!r.ok) return
    const blob = await r.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'assistant_response.pdf'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div style={{ maxWidth: 720, margin: '40px auto', fontFamily: 'system-ui' }}>
      <h2>EOC AI Agent</h2>
      <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
        <input placeholder="User ID (5 digits)" value={userId} onChange={e=>setUserId(e.target.value)} />
        <input placeholder="Password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
        <button onClick={()=>auth('register')}>Register</button>
        <button onClick={()=>auth('login')}>Login</button>
      </div>
      <div style={{ marginBottom: 12, color: '#555' }}>{status}</div>

      <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
        <input style={{ flex: 1 }} placeholder="Type (<=60 chars)" value={message} onChange={e=>setMessage(e.target.value)} />
        <button onClick={sendMessage}>Send</button>
        {!recording ? <button onClick={startRecording}>🎤 Start</button> : <button onClick={stopRecording}>⏹ Stop</button>}
        <input type="file" accept="application/pdf" onChange={e=> e.target.files && uploadPdf(e.target.files[0]) } />
        <button onClick={speakLast} disabled={!lastAssistant}>🔊 Speak</button>
        <button onClick={downloadLastPdf} disabled={!lastAssistant}>⬇️ PDF</button>
      </div>

      <div style={{ marginTop: 16, padding: 12, border: '1px solid #ddd', minHeight: 100 }}>
        {messages.map((m,i)=> <div key={i}><b>{m.role}:</b> {m.content}</div>)}
      </div>

      <div style={{ marginTop: 16 }}>
        <b>Live transcript:</b> {transcript}
      </div>
    </div>
  )
}

