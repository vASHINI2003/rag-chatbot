import { useState, useEffect, useRef } from 'react'
import { sendMessage, fetchHistory } from './api'
import MessageBubble from './components/MessageBubble'
import InputBar from './components/InputBar'

function TypingIndicator() {
  return (
    <div className="message-row assistant">
      <span className="label">Assistant</span>
      <div className="bubble typing-bubble">
        <span className="dot" /><span className="dot" /><span className="dot" />
      </div>
    </div>
  )
}

export default function App() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(
    () => localStorage.getItem('rag_session_id') || null
  )
  const bottomRef = useRef(null)

  useEffect(() => {
    if (!sessionId) return
    fetchHistory(sessionId)
      .then((history) => {
        const restored = history.flatMap((c) => [
          { role: 'user', content: c.user_message, id: `u-${c.id}` },
          { role: 'assistant', content: c.assistant_response, id: `a-${c.id}` },
        ])
        setMessages(restored)
      })
      .catch(() => {})
  }, [])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleSend = async (text) => {
    const userMsg = { role: 'user', content: text, id: `u-${Date.now()}` }
    setMessages((prev) => [...prev, userMsg])
    setLoading(true)

    const history = messages
      .filter((m) => m.role === 'user' || m.role === 'assistant')
      .slice(-10)
      .map((m) => ({ role: m.role, content: m.content }))

    try {
      const data = await sendMessage(text, sessionId, history)
      if (!sessionId) {
        setSessionId(data.session_id)
        localStorage.setItem('rag_session_id', data.session_id)
      }
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.response,
          id: `a-${Date.now()}`,
          contextUsed: data.similar_context_used,
        },
      ])
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'error', content: `Error: ${err.message}`, id: `e-${Date.now()}` },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleNewChat = () => {
    const id = crypto.randomUUID()
    setSessionId(id)
    localStorage.setItem('rag_session_id', id)
    setMessages([])
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Chatbot</h1>
        <button className="new-chat-btn" onClick={handleNewChat}>New chat</button>
      </header>

      <main className="chat-main">
        {messages.length === 0 && (
          <div className="empty-state">Send a message to start.</div>
        )}
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}
        {loading && <TypingIndicator />}
        <div ref={bottomRef} />
      </main>

      <InputBar onSend={handleSend} disabled={loading} />
    </div>
  )
}
