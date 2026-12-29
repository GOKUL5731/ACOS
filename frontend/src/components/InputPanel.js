import React, { useState, useRef, useEffect } from 'react';
import { useCognitiveStore } from '../store/cognitiveStore';
import './InputPanel.css';

function InputPanel() {
  const [inputText, setInputText] = useState('');
  const [isVoiceActive, setIsVoiceActive] = useState(false);
  const [isGestureActive, setIsGestureActive] = useState(false);
  const { inputMode, sendMessage, isProcessing, messages, setInputMode, setListening } = useCognitiveStore();
  const inputRef = useRef(null);
  const endRef = useRef(null);
  
  useEffect(() => {
    // Auto-scroll to bottom of messages
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);
  
  const handleSend = () => {
    if (inputText.trim()) {
      sendMessage({
        type: 'text_input',
        text: inputText,
        context: { input_mode: inputMode }
      });
      setInputText('');
    }
  };
  
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };
  
  const toggleVoice = () => {
    if (isVoiceActive) {
      setIsVoiceActive(false);
      setListening(false);
    } else {
      setIsVoiceActive(true);
      setListening(true);
      setInputMode('voice');
      // Simulate voice input (in production, would use Web Speech API)
      setTimeout(() => {
        setInputText('Hello ACOS, can you help me learn Python?');
        setIsVoiceActive(false);
        setListening(false);
      }, 2000);
    }
  };
  
  const toggleGesture = () => {
    setIsGestureActive(!isGestureActive);
    if (!isGestureActive) {
      setInputMode('gesture');
    }
  };
  
  const switchInputMode = (mode) => {
    setInputMode(mode);
    if (mode === 'voice') {
      toggleVoice();
    } else if (mode === 'gesture') {
      toggleGesture();
    }
  };
  
  return (
    <div className="input-panel">
      {/* Messages Display */}
      <div className="messages-container glass-dark">
        <div className="messages">
          {messages.length === 0 && (
            <div className="welcome-message">
              <h2>Welcome to ACOS</h2>
              <p>Artificial Cognitive Operating System</p>
              <p className="hint">Ask me anything or use voice/gesture input</p>
            </div>
          )}
          
          {messages.map((msg, index) => (
            <div key={index} className="message">
              {msg.understanding && (
                <div className="message-section">
                  <div className="message-label">Understanding</div>
                  <div className="message-content">
                    {msg.understanding.interpreted_meaning?.query || 'Processing...'}
                  </div>
                </div>
              )}
              
              {msg.reasoning && (
                <div className="message-section">
                  <div className="message-label">Reasoning</div>
                  <div className="message-content">
                    {msg.reasoning.conclusions?.join(', ') || 'Analyzing...'}
                  </div>
                </div>
              )}
              
              {msg.result && (
                <div className="message-section">
                  <div className="message-label">Result</div>
                  <div className="message-content">
                    {msg.result.status === 'completed' ? 'Task completed successfully' : 'Processing...'}
                  </div>
                </div>
              )}
              
              {msg.reflection && (
                <div className="message-section">
                  <div className="message-label">Learning</div>
                  <div className="message-content">
                    {msg.reflection.learned_insights?.length > 0 
                      ? `${msg.reflection.learned_insights.length} insights gained`
                      : 'No new insights'
                    }
                  </div>
                </div>
              )}
            </div>
          ))}
          
          {isProcessing && (
            <div className="message processing">
              <div className="processing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <div className="processing-text">ACOS is thinking...</div>
            </div>
          )}
          
          <div ref={endRef} />
        </div>
      </div>
      
      {/* Input Controls */}
      <div className="input-controls glass">
        {/* Mode Switcher */}
        <div className="mode-switcher">
          <button
            className={`mode-btn ${inputMode === 'text' ? 'active' : ''}`}
            onClick={() => setInputMode('text')}
            title="Text Input"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path>
              <path d="M22 6l-10 7L2 6"></path>
            </svg>
          </button>
          
          <button
            className={`mode-btn ${inputMode === 'voice' ? 'active' : ''}`}
            onClick={toggleVoice}
            title="Voice Input"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
              <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
              <line x1="12" y1="19" x2="12" y2="23"></line>
              <line x1="8" y1="23" x2="16" y2="23"></line>
            </svg>
            {isVoiceActive && <div className="voice-indicator"></div>}
          </button>
          
          <button
            className={`mode-btn ${inputMode === 'gesture' ? 'active' : ''}`}
            onClick={toggleGesture}
            title="Gesture Input"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M18 11V6a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v0"></path>
              <path d="M14 10V4a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v2"></path>
              <path d="M10 10.5V6a2 2 0 0 0-2-2v0a2 2 0 0 0-2 2v8"></path>
              <path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"></path>
            </svg>
            {isGestureActive && <div className="gesture-indicator"></div>}
          </button>
        </div>
        
        {/* Text Input */}
        {inputMode === 'text' && (
          <div className="text-input-wrapper">
            <textarea
              ref={inputRef}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask ACOS anything..."
              className="text-input"
              rows="1"
            />
            <button
              onClick={handleSend}
              disabled={!inputText.trim() || isProcessing}
              className="send-btn"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>
        )}
        
        {/* Voice Status */}
        {inputMode === 'voice' && (
          <div className="voice-status">
            {isVoiceActive ? (
              <div className="voice-active">
                <div className="voice-wave">
                  <span></span>
                  <span></span>
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span>Listening...</span>
              </div>
            ) : (
              <span>Voice input ready</span>
            )}
          </div>
        )}
        
        {/* Gesture Status */}
        {inputMode === 'gesture' && (
          <div className="gesture-status">
            {isGestureActive ? (
              <div className="gesture-active">
                <span>🖐️ Camera active - Make gestures</span>
              </div>
            ) : (
              <span>Gesture input ready</span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default InputPanel;
