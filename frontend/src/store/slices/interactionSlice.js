import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  id: null,
  hcpName: "",
  date: new Date().toISOString().split("T")[0],
  productDiscussed: "",
  sentiment: "",
  interactionType: "",
  materialsShared: [],
  notes: "",
  status: "Draft",
  isLoading: false
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    updateFormFromAI: (state, action) => {
      const { 
        interaction_id, 
        hcp_name, 
        date, 
        product_discussed, 
        sentiment, 
        interaction_type, 
        materials_shared, 
        notes, 
        status 
      } = action.payload;

      if (interaction_id) state.id = interaction_id;
      if (hcp_name !== undefined) state.hcpName = hcp_name;
      if (date !== undefined) state.date = date;
      if (product_discussed !== undefined) state.productDiscussed = product_discussed;
      if (sentiment !== undefined) state.sentiment = sentiment;
      if (interaction_type !== undefined) state.interactionType = interaction_type;
      if (materials_shared !== undefined) state.materialsShared = materials_shared;
      if (notes !== undefined) state.notes = notes;
      if (status !== undefined) state.status = status;
    },
    resetForm: () => initialState,
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    }
  }
});

export const { updateFormFromAI, resetForm, setLoading } = interactionSlice.actions;
export default interactionSlice.reducer;
