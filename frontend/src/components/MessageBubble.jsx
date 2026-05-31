function MessageBubble({ message }) {
  const isUser = message.role === 'user'
  const isError = message.role === 'error'

  return (
    <div className={`message-row ${isUser ? 'user' : 'assistant'}`}>
      <span className="label">{isUser ? 'You' : 'Assistant'}</span>
      <div className={`bubble ${isError ? 'bubble-error' : ''}`}>
        {message.content}
      </div>
      {message.contextUsed && (
        <span className="rag-badge">↑ past context used</span>
      )}
    </div>
  )
}

export default MessageBubble
