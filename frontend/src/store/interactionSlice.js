import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '/api' : 'http://localhost:8000/api');

export const logStructuredInteraction = createAsyncThunk(
  'interactions/logStructuredInteraction',
  async (interactionData) => {
    const response = await axios.post(`${API_URL}/interactions`, interactionData);
    return response.data;
  }
);

export const sendChatMessage = createAsyncThunk(
  'interactions/sendChatMessage',
  async ({ message, current_form_state }, { rejectWithValue }) => {
    try {
      const response = await axios.post(`${API_URL}/chat`, { message, current_form_state });
      return response.data;
    } catch (error) {
      if (error.response && error.response.data && error.response.data.error) {
        return rejectWithValue(error.response.data.error);
      }
      return rejectWithValue("Failed to connect to AI assistant. Please try again.");
    }
  }
);

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    formState: {
      hcp_name: '',
      interaction_type: '',
      date: '',
      time: '',
      product_discussed: '',
      discussion_notes: '',
      interaction_status: '',
      reason: '',
      follow_up: ''
    },
    chatHistory: [
      { sender: 'ai', text: 'Hello! I am your AI CRM Assistant. Let\'s log your HCP interaction. Who did you meet with, and what did you discuss?' }
    ],
    status: 'idle',
    error: null,
  },
  reducers: {
    addChatMessage: (state, action) => {
      state.chatHistory.push(action.payload);
    },
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.formState[field] = value;
    },
    updateInteraction: (state, action) => {
      state.formState = {
        ...state.formState,
        ...action.payload
      };
    },
    clearForm: (state) => {
      state.formState = {
        hcp_name: '',
        interaction_type: '',
        date: '',
        time: '',
        product_discussed: '',
        discussion_notes: '',
        interaction_status: '',
        reason: '',
        follow_up: ''
      };
      state.chatHistory = [
        { sender: 'ai', text: 'Form cleared! How else can I help you today?' }
      ];
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        // Automatically append the AI's conversational response
        if (action.payload.assistant_response) {
          state.chatHistory.push({ sender: 'ai', text: action.payload.assistant_response });
        }
        
        // Immediately sync the form fields with the extracted structured data
        if (action.payload.structured_data) {
          state.formState = {
            ...state.formState,
            ...action.payload.structured_data
          };
        }
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.chatHistory.push({ 
          sender: 'ai', 
          text: action.payload || "AI service is temporarily unavailable because the request limit has been reached. Please wait a few minutes and try again." 
        });
      });
  },
});

export const { addChatMessage, updateFormField, updateInteraction, clearForm } = interactionSlice.actions;
export default interactionSlice.reducer;
