import { create } from 'zustand';

export const useCognitiveStore = create((set, get) => ({
  // WebSocket connection
  ws: null,
  connected: false,
  
  // Cognitive state
  phase: 'idle',
  activeTasks: [],
  workingMemoryCount: 0,
  lastUpdate: null,
  
  // Memory stats
  memoryStats: {},
  knowledgeGraphStats: {},
  
  // Messages
  messages: [],
  
  // UI state
  inputMode: 'text', // text, voice, gesture
  isListening: false,
  isProcessing: false,
  
  // Actions
  connectWebSocket: (url) => {
    const ws = new WebSocket(url.replace('8000', '8001'));
    
    ws.onopen = () => {
      console.log('WebSocket connected');
      set({ ws, connected: true });
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === 'state_update') {
        set({
          phase: data.data.phase,
          activeTasks: data.data.active_tasks,
          workingMemoryCount: data.data.working_memory_count,
          lastUpdate: data.data.last_update,
          memoryStats: data.data.memory_stats,
          knowledgeGraphStats: data.data.knowledge_graph_stats
        });
      } else if (data.type === 'response') {
        set((state) => ({
          messages: [...state.messages, data],
          isProcessing: false
        }));
      }
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      set({ connected: false });
    };
    
    ws.onclose = () => {
      console.log('WebSocket disconnected');
      set({ connected: false, ws: null });
    };
  },
  
  disconnectWebSocket: () => {
    const { ws } = get();
    if (ws) {
      ws.close();
      set({ ws: null, connected: false });
    }
  },
  
  sendMessage: (message) => {
    const { ws } = get();
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(message));
      set({ isProcessing: true });
    }
  },
  
  setInputMode: (mode) => set({ inputMode: mode }),
  
  setListening: (isListening) => set({ isListening }),
  
  setProcessing: (isProcessing) => set({ isProcessing }),
  
  clearMessages: () => set({ messages: [] }),
  
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] }))
}));
