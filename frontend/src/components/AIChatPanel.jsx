import React, { useEffect, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { updateFormField, fetchHCPs } from '../features/interactions/interactionSlice';
import {
  sendChatMessage,
  setCurrentMessage,
  addUserMessage,
  clearMessages,
} from '../features/chat/chatSlice';

export default function AIChatPanel() {
  const dispatch = useDispatch();
  const { messages, currentMessage, loading, error } = useSelector(
    (state) => state.chat
  );
  const messagesEndRef = useRef(null);

  // Auto scroll to bottom on new message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  

  const handleSend = () => {
    if (!currentMessage.trim()) return;

    // Add user message to UI immediately
    dispatch(addUserMessage(currentMessage));

    // Send to backend agent
    dispatch(sendChatMessage({
  user_id: 1,
  message: currentMessage,
  interaction_id: null,
})).then((result) => {
  if (result.payload?.reply) {
    const reply = result.payload.reply;
   const data = result.payload?.extracted_data;
   console.log("Extracted data:", data);
   console.log("Full payload:", result.payload);
if (data) {
  const hcpMatch = hcps.find(h =>
    h.full_name.toLowerCase().includes((data.hcp_name || '').toLowerCase())
  );
  if (hcpMatch) dispatch(updateFormField({ field: 'hcp_id', value: String(hcpMatch.id) }));
  if (data.topics_discussed) dispatch(updateFormField({ field: 'topics_discussed', value: data.topics_discussed }));
  if (data.interaction_date) dispatch(updateFormField({ field: 'interaction_date', value: data.interaction_date }));
  if (data.interaction_time) dispatch(updateFormField({ field: 'interaction_time', value: data.interaction_time }));
}
      }
    });
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const { hcps } = useSelector((state) => state.interactions);
  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <span style={styles.aiIcon}>🤖</span>
          <div>
            <p style={styles.headerTitle}>AI Assistant</p>
            <p style={styles.headerSubtitle}>Log interaction details here via chat</p>
          </div>
        </div>
        <button
          style={styles.clearBtn}
          onClick={() => dispatch(clearMessages())}
          title="Clear chat"
        >
          🗑
        </button>
      </div>

      {/* Messages */}
      <div style={styles.messagesContainer}>
        {/* Welcome message */}
        {messages.length === 0 && (
          <div style={styles.welcomeBox}>
            <p style={styles.welcomeText}>
              Log interaction details here (e.g., "Met Dr. Smith, discussed
              Prodo-X efficacy, positive sentiment, shared brochure") or ask
              for help.
            </p>
          </div>
        )}

        {/* Chat messages */}
        {messages.map((msg, index) => (
          <div
            key={index}
            style={
              msg.role === 'user' ? styles.userMessageRow : styles.assistantMessageRow
            }
          >
            {msg.role === 'assistant' && (
              <span style={styles.assistantAvatar}>🤖</span>
            )}
            <div
              style={
                msg.role === 'user' ? styles.userBubble : styles.assistantBubble
              }
            >
              <p style={styles.messageText}>{msg.message}</p>
              <p style={styles.messageTime}>
                {new Date(msg.created_at).toLocaleTimeString([], {
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </p>
            </div>
            {msg.role === 'user' && (
              <span style={styles.userAvatar}>👤</span>
            )}
          </div>
        ))}

        {/* Loading indicator */}
        {loading && (
          <div style={styles.assistantMessageRow}>
            <span style={styles.assistantAvatar}>🤖</span>
            <div style={styles.assistantBubble}>
              <div style={styles.typingIndicator}>
                <span style={styles.dot} />
                <span style={styles.dot} />
                <span style={styles.dot} />
              </div>
            </div>
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={styles.errorMsg}>
            ❌ {typeof error === 'string' ? error : 'Something went wrong.'}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div style={styles.inputArea}>
        <textarea
          style={styles.input}
          placeholder="Describe interaction..."
          value={currentMessage}
          onChange={(e) => dispatch(setCurrentMessage(e.target.value))}
          onKeyDown={handleKeyDown}
          rows={2}
          disabled={loading}
        />
        <button
          style={loading ? styles.sendBtnDisabled : styles.sendBtn}
          onClick={handleSend}
          disabled={loading}
        >
          Log
        </button>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────
// Styles
// ─────────────────────────────────────────
const styles = {
  container: {
    fontFamily: "'Inter', sans-serif",
    backgroundColor: '#ffffff',
    borderRadius: '12px',
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
    overflow: 'hidden',
    borderLeft: '1px solid #e5e7eb',
  },
  header: {
    padding: '16px 20px',
    borderBottom: '1px solid #e5e7eb',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#f9fafb',
  },
  headerLeft: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
  },
  aiIcon: {
    fontSize: '22px',
  },
  headerTitle: {
    fontSize: '14px',
    fontWeight: '600',
    color: '#1a1a2e',
    margin: 0,
  },
  headerSubtitle: {
    fontSize: '12px',
    color: '#6b7280',
    margin: 0,
  },
  clearBtn: {
    background: 'none',
    border: 'none',
    cursor: 'pointer',
    fontSize: '16px',
    color: '#9ca3af',
  },
  messagesContainer: {
    flex: 1,
    overflowY: 'auto',
    padding: '16px',
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
  },
  welcomeBox: {
    backgroundColor: '#eff6ff',
    borderRadius: '12px',
    padding: '14px 16px',
    border: '1px solid #bfdbfe',
  },
  welcomeText: {
    fontSize: '13px',
    color: '#1e40af',
    margin: 0,
    lineHeight: '1.6',
  },
  userMessageRow: {
    display: 'flex',
    justifyContent: 'flex-end',
    alignItems: 'flex-end',
    gap: '8px',
  },
  assistantMessageRow: {
    display: 'flex',
    justifyContent: 'flex-start',
    alignItems: 'flex-end',
    gap: '8px',
  },
  userBubble: {
    backgroundColor: '#2563eb',
    color: '#fff',
    padding: '10px 14px',
    borderRadius: '16px 16px 4px 16px',
    maxWidth: '75%',
  },
  assistantBubble: {
    backgroundColor: '#f3f4f6',
    color: '#111827',
    padding: '10px 14px',
    borderRadius: '16px 16px 16px 4px',
    maxWidth: '75%',
  },
  messageText: {
    fontSize: '13px',
    margin: 0,
    lineHeight: '1.6',
    whiteSpace: 'pre-wrap',
  },
  messageTime: {
    fontSize: '10px',
    opacity: 0.6,
    margin: '4px 0 0 0',
    textAlign: 'right',
  },
  userAvatar: {
    fontSize: '18px',
  },
  assistantAvatar: {
    fontSize: '18px',
  },
  typingIndicator: {
    display: 'flex',
    gap: '4px',
    alignItems: 'center',
    padding: '4px 0',
  },
  dot: {
    width: '7px',
    height: '7px',
    backgroundColor: '#9ca3af',
    borderRadius: '50%',
    display: 'inline-block',
    animation: 'bounce 1.2s infinite ease-in-out',
  },
  errorMsg: {
    backgroundColor: '#fee2e2',
    color: '#991b1b',
    padding: '10px 14px',
    borderRadius: '8px',
    fontSize: '13px',
  },
  inputArea: {
    padding: '12px 16px',
    borderTop: '1px solid #e5e7eb',
    display: 'flex',
    gap: '10px',
    alignItems: 'flex-end',
    backgroundColor: '#f9fafb',
  },
  input: {
    flex: 1,
    padding: '10px 14px',
    border: '1px solid #d1d5db',
    borderRadius: '10px',
    fontSize: '13px',
    fontFamily: "'Inter', sans-serif",
    resize: 'none',
    outline: 'none',
    backgroundColor: '#ffffff',
    color: '#111827',
  },
  sendBtn: {
    padding: '10px 20px',
    backgroundColor: '#2563eb',
    color: '#fff',
    border: 'none',
    borderRadius: '10px',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: '600',
    fontFamily: "'Inter', sans-serif",
  },
  sendBtnDisabled: {
    padding: '10px 20px',
    backgroundColor: '#93c5fd',
    color: '#fff',
    border: 'none',
    borderRadius: '10px',
    cursor: 'not-allowed',
    fontSize: '14px',
    fontWeight: '600',
    fontFamily: "'Inter', sans-serif",
  },
};