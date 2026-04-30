import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import MessageList from './MessageList';
import ChatInput from './ChatInput';
import { sendMessage, addMessage } from '../../store/slices/chatSlice';

const ChatPanel = () => {
  const dispatch = useDispatch();
  const { messages, isLoading, error } = useSelector((state) => state.chat);
  const interactionId = useSelector((state) => state.interaction.id);

  const handleSend = (text) => {
    // Add user message immediately
    dispatch(addMessage({
      role: 'user',
      content: text,
      timestamp: new Date().toISOString()
    }));

    // Prepare history for API
    const history = messages.map(m => ({ role: m.role, content: m.content }));

    // Send to AI
    dispatch(sendMessage({ message: text, interactionId, history }));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div className="panel-header">
        AI Assistant
      </div>
      <MessageList messages={messages} isLoading={isLoading} error={error} />
      <ChatInput onSend={handleSend} disabled={isLoading} />
    </div>
  );
};

export default ChatPanel;
