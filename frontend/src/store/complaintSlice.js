import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

// Submit complaint
export const submitComplaint = createAsyncThunk(
  'complaints/submit',
  async (formData, { rejectWithValue }) => {
    try {
      const response = await api.post('/complaints/', formData)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response.data)
    }
  }
)

// Fetch all complaints
export const fetchComplaints = createAsyncThunk(
  'complaints/fetchAll',
  async () => {
    const response = await api.get('/complaints/')
    return response.data
  }
)

// Extract from file using AI
export const extractFromFile = createAsyncThunk(
  'complaints/extract',
  async (file, { rejectWithValue }) => {
    try {
      const formData = new FormData()
      formData.append('file', file)
      const response = await api.post('/complaints/extract', formData)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response.data)
    }
  }
)

const complaintSlice = createSlice({
  name: 'complaints',
  initialState: {
    list          : [],
    current       : null,
    loading       : false,
    extracting    : false,
    extractProgress: 0,
    error         : null,
    aiMessages    : [],
    extractedData : null,
  },
  reducers: {
    setExtractProgress: (state, action) => {
      state.extractProgress = action.payload
    },
    addAiMessage: (state, action) => {
      state.aiMessages.push(action.payload)
    },
    clearExtracted: (state) => {
      state.extractedData = null
      state.extractProgress = 0
    }
  },
  extraReducers: (builder) => {
    builder
      // Submit
      .addCase(submitComplaint.pending,   (state) => { state.loading = true })
      .addCase(submitComplaint.fulfilled, (state, action) => {
        state.loading = false
        state.list.unshift(action.payload)
      })
      .addCase(submitComplaint.rejected,  (state, action) => {
        state.loading = false
        state.error = action.payload
      })
      // Fetch all
      .addCase(fetchComplaints.fulfilled, (state, action) => {
        state.list = action.payload
      })
      // Extract
      .addCase(extractFromFile.pending,   (state) => { state.extracting = true; state.extractProgress = 10 })
      .addCase(extractFromFile.fulfilled, (state, action) => {
        state.extracting = false
        state.extractProgress = 100
        state.extractedData = action.payload
      })
      .addCase(extractFromFile.rejected,  (state) => {
        state.extracting = false
        state.extractProgress = 0
      })
  }
})

export const { setExtractProgress, addAiMessage, clearExtracted } = complaintSlice.actions
export default complaintSlice.reducer