// frontend/src/components/ScenarioValueForm.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000';

// Added props: initialData (for editing), isEditing (boolean)
function ScenarioValueForm({ scenarioId, initialData, isEditing, onSubmitSuccess, onCancel }) {
  // State for form inputs
  const [formulaIdStr, setFormulaIdStr] = useState('');
  const [valueStr, setValueStr] = useState('');
  const [active, setActive] = useState(true);

  // State for handling submission process and errors
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  // --- NEW: Effect to pre-fill form when editing ---
  useEffect(() => {
    if (isEditing && initialData) {
      setFormulaIdStr(initialData.formulaid.toString());
      setValueStr(initialData.value.toString());
      setActive(initialData.active);
    } else {
      // Reset form if switching back to Add mode or no initial data
      setFormulaIdStr('');
      setValueStr('');
      setActive(true);
    }
  }, [isEditing, initialData]); // Re-run if mode or data changes
  // -------------------------------------------------

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);

    const formulaId = parseInt(formulaIdStr, 10);
    const value = parseFloat(valueStr);

    // Validation
    if (isNaN(formulaId) || formulaId <= 0) { setError('Valid Formula ID is required.'); return; }
    if (valueStr.trim() === '' || isNaN(value)) { setError('Valid Value is required.'); return; }

    const scenarioValueData = {
      // For PUT, only send fields that can be updated (value, active)
      value: value,
      active: active,
    };
     const createPayload = { // For POST
         formulaid: formulaId,
         value: value,
         active: active,
     };

    setIsSubmitting(true);

    try {
      let response;
      if (isEditing) {
        // --- Call PUT endpoint for editing ---
        console.log(`Updating scenario value for scenario ${scenarioId}, formula ${formulaId}:`, scenarioValueData);
        response = await axios.put(`${API_URL}/scenarios/${scenarioId}/values/${formulaId}`, scenarioValueData);
        console.log('Scenario value updated:', response.data);
        // -----------------------------------
      } else {
        // --- Call POST endpoint for creating ---
        console.log(`Submitting scenario value for scenario ${scenarioId}:`, createPayload);
        response = await axios.post(`${API_URL}/scenarios/${scenarioId}/values`, createPayload);
        console.log('Scenario value created:', response.data);
        // ------------------------------------
      }
      onSubmitSuccess(); // Notify parent to refresh list and hide form/reset edit state
      // Resetting form is now handled by useEffect when initialData becomes null
    } catch (err) {
      console.error(`Error ${isEditing ? 'updating' : 'creating'} scenario value:`, err);
      setError(err.response?.data?.detail || err.message || `Failed to ${isEditing ? 'update' : 'create'} scenario value.`);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '10px', marginBottom: '15px' }}>
      <h4>{isEditing ? 'Edit Formula Value in Scenario' : 'Add Formula Value to Scenario'}</h4>
      <form onSubmit={handleSubmit}>
        {/* TODO: Replace Formula ID input with searchable dropdown later */}
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="formulaId" style={{ display: 'inline-block', width: '90px'}}>Formula ID:* </label>
          <input
            type="number"
            id="formulaId"
            value={formulaIdStr}
            onChange={(e) => setFormulaIdStr(e.target.value)}
            required
            disabled={isEditing} // <-- Disable Formula ID when editing
            style={{width: '100px', background: isEditing ? '#eee' : 'white'}}
          />
           {!isEditing && <small> (ID of the base value cell)</small>}
        </div>
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="value" style={{ display: 'inline-block', width: '90px'}}>Value:* </label>
          <input
            type="number"
            step="any"
            id="value"
            value={valueStr}
            onChange={(e) => setValueStr(e.target.value)}
            required
            style={{width: '100px'}}
           />
        </div>
        <div style={{ marginBottom: '10px' }}>
           <label style={{ display: 'inline-block', width: '90px'}}>&nbsp;</label> {/* Spacer */}
          <label>
            <input
              type="checkbox"
              checked={active}
              onChange={(e) => setActive(e.target.checked)}
            /> Active
          </label>
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? (isEditing ? 'Saving...' : 'Adding...') : (isEditing ? 'Save Changes' : 'Add Value')}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default ScenarioValueForm;