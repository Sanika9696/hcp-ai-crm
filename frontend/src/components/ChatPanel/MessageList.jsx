import React, { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';

const MessageList = ({ messages, isLoading, error }) => {
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isLoading, error]);

  return (
    <div 
      ref={scrollRef}
      style={{ 
        flex: 1, 
        padding: '24px', 
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column'
      }}
    >
      {messages.length === 0 && (
        <div style={{ textAlign: 'center', color: 'var(--text-secondary)', marginTop: '40px' }}>
          <p>No messages yet. Start by describing an interaction.</p>
          <p style={{ fontSize: '12px', marginTop: '8px' }}>Example: "Today I met Dr. Sarah Smith and discussed CardioMax..."</p>
        </div>
      )}
      {messages.map((msg, index) => (
        <MessageBubble key={index} message={msg} />
      ))}
      {isLoading && (
        <div className="chat-message assistant">
          <div className="bubble" style={{ display: 'inline-block' }}>
            <div className="typing-indicator">
              <div className="dot"></div>
              <div className="dot"></div>
              <div className="dot"></div>
            </div>
          </div>
        </div>
      )}
      {error && (
        <div className="chat-message assistant">
          <div className="bubble" style={{ 
            display: 'inline-block', 
            backgroundColor: 'var(--error-bg, #fee)', 
            border: '1px solid var(--error-border, #fcc)',
            color: 'var(--error-text, #c00)',
            padding: '12px 16px',
            borderRadius: '8px',
            maxWidth: '80%'
          }}>
            <div style={{ fontWeight: 600, marginBottom: '4px' }}>Error</div>
            <div style={{ fontSize: '14px' }}>{error}</div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MessageList;
