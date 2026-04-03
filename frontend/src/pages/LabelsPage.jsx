// frontend/src/pages/LabelsPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import LabelList from '../components/LabelList';
import LabelForm from '../components/LabelForm';

const API_URL = 'http://127.0.0.1:8000';

function LabelsPage() {
  const [labels, setLabels] = useState([]);
  const [loading, setLoading] = useState(true); // For initial load indication
  const [error, setError] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);

  // --- Corrected fetch function ---
  const fetchLabels = useCallback(async () => {
    // setError should be cleared before potential fetch attempt
    setError(null);
    console.log("Fetching labels...");
    try {
      const response = await axios.get(`${API_URL}/formula-labels/`, { params: { limit: 1000 } });
      setLabels(response.data || []);
      console.log("Labels fetched.");
    } catch (err) {
      console.error("Error fetching labels:", err);
      setError(err.message || 'Failed to fetch labels');
      setLabels([]); // Clear data on error
    } finally {
      // --- Always set loading false after attempt ---
      setLoading(false);
    }
  // --- Ensure dependency array is empty ---
  }, []); // <--- CORRECTED: Empty dependency array
  // ---------------------------------------

  // Initial fetch on mount
  useEffect(() => {
    setLoading(true); // Set loading true before initial fetch
    fetchLabels();
  }, [fetchLabels]); // Depends on the stable fetchLabels function reference

  // Handler for successful form submission
  const handleAddSuccess = useCallback(() => {
    setShowAddForm(false);
    // Optional: setLoading(true); // You can uncomment this for visual feedback during refresh
    fetchLabels(); // Refresh the list
  }, [fetchLabels]); // Depends on stable fetchLabels reference

  return (
    <div>
      <h2>Formula Labels</h2>

      {/* Show error */}
      {error && <div style={{ color: 'red', marginBottom: '10px' }}>Error: {error}</div>}

      {!showAddForm && (
        <button onClick={() => setShowAddForm(true)} style={{ marginBottom: '15px' }} disabled={loading}>
          {/* Disable button while initially loading */}
          Add New Label
        </button>
      )}

      {showAddForm && (
        <LabelForm
          onSubmitSuccess={handleAddSuccess}
          onCancel={() => setShowAddForm(false)}
        />
      )}

      {/* Display the list */}
      {(loading && labels.length === 0) ? (
        <div>Loading labels...</div>
      ) : (
        <LabelList labels={labels} />
      )}
      {/* Optional subtle loading indicator during refresh */}
      {loading && labels.length > 0 && <div style={{marginTop: '10px', fontStyle: 'italic'}}>Refreshing...</div>}

    </div>
  );
}

export default LabelsPage;