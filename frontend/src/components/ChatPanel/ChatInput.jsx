import React, { useState } from 'react';

const ChatInput = ({ onSend, disabled }) => {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim() && !disabled) {
      onSend(text);
      setText('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} style={{ 
      padding: '16px 24px', 
      borderTop: '1px solid var(--border-light)',
      backgroundColor: 'white',
      display: 'flex',
      gap: '12px',
      alignItems: 'flex-end'
    }}>
      <textarea
        rows="1"
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a message to update the interaction..."
        disabled={disabled}
        style={{
          flex: 1,
          padding: '12px 16px',
          borderRadius: '8px',
          border: '1px solid var(--border-light)',
          resize: 'none',
          fontFamily: 'inherit',
          fontSize: '14px',
          outline: 'none'
        }}
      />
      <button
        type="submit"
        disabled={!text.trim() || disabled}
        style={{
          padding: '10px 20px',
          backgroundColor: 'var(--primary-navy)',
          color: 'white',
          border: 'none',
          borderRadius: '8px',
          fontWeight: '600',
          cursor: 'pointer',
          opacity: (!text.trim() || disabled) ? 0.6 : 1,
          height: '42px'
        }}
      >
        Send
      </button>
    </form>
  );
};

export default ChatInput;
