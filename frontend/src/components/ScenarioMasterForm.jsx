// frontend/src/components/ScenarioMasterForm.jsx
import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000';

function ScenarioMasterForm({ onSubmitSuccess, onCancel }) {
  const [name, setName] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]); // Default to today YYYY-MM-DD
  const [remarks, setRemarks] = useState('');
  const [active, setActive] = useState(true); // Default to active

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    if (!name.trim()) { setError('Scenario Name is required.'); return; }
    if (!date) { setError('Date is required.'); return; }

    const scenarioData = {
        name: name.trim(),
        date: date, // Should be YYYY-MM-DD string
        remarks: remarks.trim(),
        active: active
    };
    setIsSubmitting(true);

    try {
      const response = await axios.post(`${API_URL}/scenarios/`, scenarioData);
      console.log('Scenario Master created:', response.data);
      onSubmitSuccess(); // Notify parent
      // Reset form
      setName('');
      setDate(new Date().toISOString().split('T')[0]);
      setRemarks('');
      setActive(true);
    } catch (err) {
      console.error('Error creating scenario master:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to create scenario master.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '15px', marginBottom: '15px' }}>
      <h4>Create New Scenario</h4>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="scenarioname">Name:* </label>
          <input type="text" id="scenarioname" value={name} onChange={(e) => setName(e.target.value)} required />
        </div>
        <div style={{ marginTop: '10px' }}>
          <label htmlFor="scenariodate">Date:* </label>
          <input type="date" id="scenariodate" value={date} onChange={(e) => setDate(e.target.value)} required />
        </div>
        <div style={{ marginTop: '10px' }}>
          <label htmlFor="scenarioremarks">Remarks: </label>
          <input type="text" id="scenarioremarks" value={remarks} onChange={(e) => setRemarks(e.target.value)} />
        </div>
        <div style={{ marginTop: '10px' }}>
          <label>
            <input type="checkbox" checked={active} onChange={(e) => setActive(e.target.checked)} /> Active
          </label>
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Creating...' : 'Create Scenario'}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default ScenarioMasterForm;