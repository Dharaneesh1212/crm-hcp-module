import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { addChatMessage, sendChatMessage } from '../store/interactionSlice';
import { MessageSquare, Send, Bot } from 'lucide-react';

const ChatInterface = () => {
  const dispatch = useDispatch();
  const chatHistory = useSelector((state) => state.interactions.chatHistory);
  const currentFormState = useSelector((state) => state.interactions.formState);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory, loading]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input;
    setInput('');
    dispatch(addChatMessage({ sender: 'user', text: userMessage }));
    
    setLoading(true);
    const resultAction = await dispatch(sendChatMessage({ message: userMessage, current_form_state: currentFormState }));
    if (sendChatMessage.rejected.match(resultAction)) {
        setInput(userMessage); // Restore typed message on failure
    }
    setLoading(false);
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <Bot size={26} color="var(--primary)" /> 
        AI CRM Assistant
      </div>
      
      <div className="chat-messages">
        {chatHistory.map((msg, index) => (
          <div key={index} className={`chat-message-wrapper ${msg.sender === 'user' ? 'message-user-wrapper' : 'message-ai-wrapper'}`}>
            <div className={`chat-message ${msg.sender === 'user' ? 'message-user' : 'message-ai'}`}>
              {msg.text}
            </div>
          </div>
        ))}
        {loading && (
          <div className="chat-message-wrapper message-ai-wrapper">
            <div className="chat-message message-ai typing-indicator">
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
              <div className="typing-dot"></div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form className="chat-input-area" onSubmit={handleSend}>
        <input
          type="text"
          className="form-control"
          placeholder="Log a meeting, update notes, or ask for help..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
          autoComplete="off"
        />
        <button type="submit" className="btn-send" disabled={loading || !input.trim()}>
          <Send size={20} strokeWidth={2.5} />
        </button>
      </form>
    </div>
  );
};

export default ChatInterface;
