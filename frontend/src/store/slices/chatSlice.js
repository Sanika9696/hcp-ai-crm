import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../services/api';
import { updateFormFromAI } from './interactionSlice';

export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, interactionId, history }, { dispatch }) => {
    try {
      const response = await api.post('/chat', {
        message,
        interaction_id: interactionId,
        history
      });
      
      const { response: botResponse, form_data, interaction_id, tool_used } = response.data;
      
      if (form_data) {
        dispatch(updateFormFromAI(form_data));
      } else if (interaction_id) {
        dispatch(updateFormFromAI({ interaction_id }));
      }
      
      return {
        role: 'assistant',
        content: botResponse,
        toolUsed: tool_used,
        timestamp: new Date().toISOString()
      };
    } catch (error) {
      let errorMessage = "Failed to send message";
      
      if (error.response) {
        // Handle different HTTP error statuses
        if (error.response.status === 429) {
          errorMessage = "Rate limit exceeded. Please wait a moment and try again.";
        } else if (error.response.status === 500) {
          errorMessage = error.response.data?.detail || "Server error. Please try again.";
        } else if (error.response.data?.detail) {
          errorMessage = error.response.data.detail;
        } else if (error.response.data?.error) {
          errorMessage = error.response.data.error;
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      throw errorMessage;
    }
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    isLoading: false,
    error: null
  },
  reducers: {
    addMessage: (state, action) => {
      state.messages.push(action.payload);
    },
    clearHistory: (state) => {
      state.messages = [];
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.isLoading = false;
        state.messages.push(action.payload);
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message;
      });
  }
});

export const { addMessage, clearHistory } = chatSlice.actions;
export default chatSlice.reducer;
