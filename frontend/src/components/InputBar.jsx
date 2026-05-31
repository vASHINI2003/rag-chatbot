import { useState, useRef } from 'react'

function InputBar({ onSend, disabled }) {
  const [text, setText] = useState('')
  const ref = useRef(null)

  const submit = () => {
    if (!text.trim() || disabled) return
    onSend(text.trim())
    setText('')
    if (ref.current) ref.current.style.height = 'auto'
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  const handleChange = (e) => {
    setText(e.target.value)
    e.target.style.height = 'auto'
    e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px'
  }

  return (
    <div className="input-bar">
      <textarea
        ref={ref}
        value={text}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        placeholder="Type a message..."
        rows={1}
        disabled={disabled}
        className="chat-textarea"
      />
      <button onClick={submit} disabled={disabled || !text.trim()} className="send-btn">
        Send
      </button>
    </div>
  )
}

export default InputBar
