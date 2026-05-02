import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from "../../api/axisConfig";
// ─────────────────────────────────────────
// Async Thunks
// ─────────────────────────────────────────

// Fetch all HCPs for dropdown
export const fetchHCPs = createAsyncThunk('interactions/fetchHCPs', async () => {
  const response = await api.get('/hcps/');
  return response.data;
});

// Fetch all materials
export const fetchMaterials = createAsyncThunk('interactions/fetchMaterials', async () => {
  const response = await api.get('/interactions/materials/');
  return response.data;
});

// Log a new interaction via form
export const logInteraction = createAsyncThunk(
  'interactions/logInteraction',
  async (payload, { rejectWithValue }) => {
    try {
      const response = await api.post('/interactions/', payload);
      return response.data;
    } catch (err) {
      return rejectWithValue(err.response.data); 
    }
  }
);

// Fetch interactions by HCP
export const fetchInteractionsByHCP = createAsyncThunk(
  'interactions/fetchByHCP',
  async (hcpId) => {
    const response = await api.get(`/interactions/hcp/${hcpId}`);
    return response.data;
  }
);

// Update interaction
export const updateInteraction = createAsyncThunk(
  'interactions/update',
  async ({ id, payload }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/interactions/${id}`, payload);
      return response.data;
    } catch (err) {
      return rejectWithValue(err.response.data);
    }
  }
);

// ─────────────────────────────────────────
// Initial State
// ─────────────────────────────────────────
const initialState = {
  hcps: [],
  materials: [],
  interactions: [],
  currentInteraction: null,
  loading: false,
  success: false,
  error: null,
  form: {
    hcp_id: '',
    interaction_type_id: '',
    interaction_date: '',
    interaction_time: '',
    topics_discussed: '',
    attendees: [],
    materials: [],
    follow_up_required: false,
    follow_up_notes: '',
    logged_via: 'form',
  },
};

// ─────────────────────────────────────────
// Slice
// ─────────────────────────────────────────
const interactionSlice = createSlice({
  name: 'interactions',
  initialState,
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm: (state) => {
      state.form = initialState.form;
      state.success = false;
      state.error = null;
    },
    clearStatus: (state) => {
      state.success = false;
      state.error = null;
    },
    setLoggedVia: (state, action) => {
      state.form.logged_via = action.payload;
    },
  },
  extraReducers: (builder) => {
    // Fetch HCPs
    builder.addCase(fetchHCPs.fulfilled, (state, action) => {
      state.hcps = action.payload;
    });

    // Fetch Materials
    builder.addCase(fetchMaterials.fulfilled, (state, action) => {
      state.materials = action.payload;
    });

    // Log Interaction
    builder.addCase(logInteraction.pending, (state) => {
      state.loading = true;
      state.success = false;
      state.error = null;
    });
    builder.addCase(logInteraction.fulfilled, (state, action) => {
      state.loading = false;
      state.success = true;
      state.currentInteraction = action.payload;
    });
    builder.addCase(logInteraction.rejected, (state, action) => {
      state.loading = false;
      state.error = action.payload || 'Failed to log interaction';
    });

    // Fetch by HCP
    builder.addCase(fetchInteractionsByHCP.fulfilled, (state, action) => {
      state.interactions = action.payload;
    });

    // Update Interaction
    builder.addCase(updateInteraction.fulfilled, (state, action) => {
      state.currentInteraction = action.payload;
      state.success = true;
    });
  },
});

export const { updateFormField, resetForm, clearStatus, setLoggedVia } =
  interactionSlice.actions;

export default interactionSlice.reducer;