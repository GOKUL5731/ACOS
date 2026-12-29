import React from 'react';
import { useCognitiveStore } from '../store/cognitiveStore';
import './HUD.css';

function HUD() {
  const { 
    phase, 
    connected, 
    memoryStats, 
    knowledgeGraphStats,
    workingMemoryCount,
    lastUpdate
  } = useCognitiveStore();
  
  const formatTime = (timestamp) => {
    if (!timestamp) return 'Never';
    return new Date(timestamp).toLocaleTimeString();
  };
  
  return (
    <div className="hud">
      {/* Top Header Bar */}
      <div className="hud-header">
        <div className="logo-section">
          <div className="logo-icon">
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
              <circle cx="16" cy="16" r="14" stroke="url(#gradient)" strokeWidth="2"/>
              <circle cx="16" cy="16" r="8" fill="url(#gradient)" opacity="0.3"/>
              <circle cx="16" cy="16" r="4" fill="url(#gradient)"/>
              <defs>
                <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#8B5CF6"/>
                  <stop offset="100%" stopColor="#6366F1"/>
                </linearGradient>
              </defs>
            </svg>
          </div>
          <div className="logo-text">
            <div className="logo-title">ACOS</div>
            <div className="logo-subtitle">Artificial Cognitive OS</div>
          </div>
        </div>
        
        <div className="status-indicators">
          <div className={`status-pill ${connected ? 'connected' : 'disconnected'}`}>
            <span className="status-dot"></span>
            <span>{connected ? 'Connected' : 'Disconnected'}</span>
          </div>
          
          <div className="phase-pill">
            <span className="phase-label">Phase:</span>
            <span className="phase-value">{phase.toUpperCase()}</span>
          </div>
        </div>
      </div>
      
      {/* Left Sidebar - Memory */}
      <div className="hud-sidebar hud-left">
        <div className="sidebar-header">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <path d="M4 4C4 2.89543 4.89543 2 6 2H14C15.1046 2 16 2.89543 16 4V16C16 17.1046 15.1046 18 14 18H6C4.89543 18 4 17.1046 4 16V4Z" stroke="#8B5CF6" strokeWidth="1.5"/>
            <path d="M7 7H13M7 10H13M7 13H10" stroke="#8B5CF6" strokeWidth="1.5" strokeLinecap="round"/>
          </svg>
          <span>Memory System</span>
        </div>
        
        <div className="memory-grid">
          <div className="memory-card">
            <div className="memory-icon">⚡</div>
            <div className="memory-label">Working</div>
            <div className="memory-value">{workingMemoryCount}</div>
            <div className="memory-bar">
              <div className="memory-bar-fill" style={{width: `${(workingMemoryCount/7)*100}%`}}></div>
            </div>
          </div>
          
          {memoryStats.long_term_memory && (
            <div className="memory-card">
              <div className="memory-icon">🧠</div>
              <div className="memory-label">Long-term</div>
              <div className="memory-value">{memoryStats.long_term_memory.count}</div>
              <div className="memory-sub">{memoryStats.long_term_memory.consolidated_count} consolidated</div>
            </div>
          )}
          
          {memoryStats.semantic_memory && (
            <div className="memory-card">
              <div className="memory-icon">🔗</div>
              <div className="memory-label">Concepts</div>
              <div className="memory-value">{memoryStats.semantic_memory.concept_count}</div>
            </div>
          )}
          
          {memoryStats.experience_memory && (
            <div className="memory-card">
              <div className="memory-icon">💡</div>
              <div className="memory-label">Experiences</div>
              <div className="memory-value">{memoryStats.experience_memory.experience_count}</div>
            </div>
          )}
        </div>
      </div>
      
      {/* Right Sidebar - Knowledge */}
      <div className="hud-sidebar hud-right">
        <div className="sidebar-header">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="10" r="8" stroke="#6366F1" strokeWidth="1.5"/>
            <circle cx="10" cy="6" r="2" fill="#6366F1"/>
            <circle cx="6" cy="13" r="2" fill="#6366F1"/>
            <circle cx="14" cy="13" r="2" fill="#6366F1"/>
            <path d="M10 8L7 11.5M10 8L13 11.5" stroke="#6366F1" strokeWidth="1.5"/>
          </svg>
          <span>Knowledge Graph</span>
        </div>
        
        <div className="knowledge-grid">
          {knowledgeGraphStats.node_count !== undefined && (
            <>
              <div className="knowledge-card">
                <div className="knowledge-label">Nodes</div>
                <div className="knowledge-value">{knowledgeGraphStats.node_count}</div>
              </div>
              <div className="knowledge-card">
                <div className="knowledge-label">Edges</div>
                <div className="knowledge-value">{knowledgeGraphStats.edge_count}</div>
              </div>
            </>
          )}
          
          {knowledgeGraphStats.node_types && (
            <div className="knowledge-card">
              <div className="knowledge-label">Types</div>
              <div className="knowledge-value">
                {Object.keys(knowledgeGraphStats.node_types).length}
              </div>
            </div>
          )}
        </div>
        
        <div className="system-time">
          <div className="time-label">Last Update</div>
          <div className="time-value">{formatTime(lastUpdate)}</div>
        </div>
      </div>
      
      {/* Bottom Progress Bar */}
      <div className="hud-progress">
        <div className="progress-label">Cognitive Pipeline</div>
        <div className="progress-steps">
          {['perceive', 'understand', 'remember', 'reason', 'plan', 'execute', 'verify', 'reflect', 'learn', 'improve'].map((p, i) => (
            <div 
              key={p}
              className={`progress-step ${phase === p ? 'active' : ''} ${getPhaseIndex(phase) > i ? 'completed' : ''}`}
              title={p}
            >
              <div className="step-number">{i + 1}</div>
              <div className="step-label">{p}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function getPhaseIndex(phase) {
  const phases = ['perceive', 'understand', 'remember', 'reason', 'plan', 'execute', 'verify', 'reflect', 'learn', 'improve'];
  return phases.indexOf(phase);
}

export default HUD;
