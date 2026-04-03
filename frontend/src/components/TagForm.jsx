// frontend/src/components/TagForm.jsx
import React, { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000';

function TagForm({ onSubmitSuccess, onCancel }) {
  const [tagName, setTagName] = useState(''); // State for tag name
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    if (!tagName.trim()) {
      setError('Tag Name is required.');
      return;
    }

    const tagData = { tag: tagName.trim() }; // API expects 'tag' field
    setIsSubmitting(true);

    try {
      const response = await axios.post(`${API_URL}/tags/`, tagData); // Use /tags/ endpoint
      console.log('Tag created:', response.data);
      onSubmitSuccess(); // Notify parent
      setTagName(''); // Clear form
    } catch (err) {
      console.error('Error creating tag:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to create tag.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '15px', marginBottom: '15px' }}>
      <h4>Create New Tag</h4>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="tagname">Tag Name: </label>
          <input
            type="text"
            id="tagname"
            value={tagName}
            onChange={(e) => setTagName(e.target.value)}
            required
            style={{width: "calc(100% - 110px)"}}
          />
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Creating...' : 'Create Tag'}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default TagForm;