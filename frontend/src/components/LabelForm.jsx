// frontend/src/components/LabelForm.jsx
import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000';

function LabelForm({ onSubmitSuccess, onCancel }) {
  const [name, setName] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    if (!name.trim()) {
      setError('Label Name is required.');
      return;
    }

    const labelData = { name: name.trim() };
    setIsSubmitting(true);

    try {
      const response = await axios.post(`${API_URL}/formula-labels/`, labelData);
      console.log('Label created:', response.data);
      onSubmitSuccess(); // Notify parent
      setName(''); // Clear form
    } catch (err) {
      console.error('Error creating label:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to create label.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '15px', marginBottom: '15px' }}>
      <h4>Create New Label</h4>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="labelname">Name: </label>
          <input
            type="text"
            id="labelname"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            style={{width: "calc(100% - 110px)"}}
          />
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Creating...' : 'Create Label'}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default LabelForm;