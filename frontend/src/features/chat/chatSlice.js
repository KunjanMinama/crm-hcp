import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axisConfig';

// ─────────────────────────────────────────
// Async Thunks
// ─────────────────────────────────────────

// Send message to AI agent
export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async (payload, { rejectWithValue }) => {
    try {
      const response = await api.post('/chat/', payload);
      return response.data;
    } catch (err) {
      return rejectWithValue(err.response.data);
    }
  }
);

// Fetch chat history
export const fetchChatHistory = createAsyncThunk(
  'chat/fetchHistory',
  async ({ userId, interactionId }) => {
    const params = interactionId ? `?interaction_id=${interactionId}` : '';
    const response = await api.get(`/chat/history/${userId}${params}`);
    return response.data;
  }
);

// Clear chat history
export const clearChatHistory = createAsyncThunk(
  'chat/clearHistory',
  async (userId) => {
    await api.delete(`/chat/history/${userId}`);
    return true;
  }
);

// ─────────────────────────────────────────
// Initial State
// ─────────────────────────────────────────
const initialState = {
  messages: [],
  currentMessage: '',
  loading: false,
  error: null,
  lastInteractionId: null,
  extractedData: null,
};

// ─────────────────────────────────────────
// Slice
// ─────────────────────────────────────────
const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    setCurrentMessage: (state, action) => {
      state.currentMessage = action.payload;
    },
    addUserMessage: (state, action) => {
      state.messages.push({
        role: 'user',
        message: action.payload,
        created_at: new Date().toISOString(),
      });
    },
    clearMessages: (state) => {
      state.messages = [];
      state.extractedData = null;
      state.lastInteractionId = null;
    },
    clearError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    // Send Message
    builder.addCase(sendChatMessage.pending, (state) => {
      state.loading = true;
      state.error = null;
    });
    builder.addCase(sendChatMessage.fulfilled, (state, action) => {
      state.loading = false;
      state.messages.push({
        role: 'assistant',
        message: action.payload.reply,
        created_at: new Date().toISOString(),
      });
      if (action.payload.interaction_id) {
        state.lastInteractionId = action.payload.interaction_id;
      }
      if (action.payload.extracted_data) {
        state.extractedData = action.payload.extracted_data;
      }
      state.currentMessage = '';
    });
    builder.addCase(sendChatMessage.rejected, (state, action) => {
      state.loading = false;
      state.error = action.payload || 'Failed to send message';
    });

    // Fetch History
    builder.addCase(fetchChatHistory.fulfilled, (state, action) => {
      state.messages = action.payload;
    });

    // Clear History
    builder.addCase(clearChatHistory.fulfilled, (state) => {
      state.messages = [];
    });
  },
});

export const { setCurrentMessage, addUserMessage, clearMessages, clearError } =
  chatSlice.actions;

export default chatSlice.reducer;