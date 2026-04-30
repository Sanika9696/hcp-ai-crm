import React from 'react';

const MessageBubble = ({ message }) => {
  const isAssistant = message.role === 'assistant';

  return (
    <div className={`chat-message ${message.role}`}>
      {isAssistant && message.toolUsed && (
        <span className="tool-tag">[{message.toolUsed}]</span>
      )}
      <div className="bubble">
        {message.content}
      </div>
      <div style={{ fontSize: '10px', color: 'var(--text-secondary)', marginTop: '4px', textAlign: isAssistant ? 'left' : 'right' }}>
        {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
      </div>
    </div>
  );
};

export default MessageBubble;
