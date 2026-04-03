// frontend/src/pages/ScenariosPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import ScenarioMasterList from '../components/ScenarioMasterList'; // Import list
import ScenarioMasterForm from '../components/ScenarioMasterForm'; // Import form

const API_URL = 'http://127.0.0.1:8000';

function ScenariosPage() {
  const [scenarios, setScenarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);

  // Function to fetch scenario masters
  const fetchScenarios = useCallback(async () => {
    setError(null);
    console.log("Fetching scenarios...");
    try {
      const response = await axios.get(`${API_URL}/scenarios/`, { params: { limit: 1000 } });
      setScenarios(response.data || []);
      console.log("Scenarios fetched.");
    } catch (err) {
      console.error("Error fetching scenarios:", err);
      setError(err.message || 'Failed to fetch scenarios');
      setScenarios([]);
    } finally {
        setLoading(false);
    }
  }, []); // Empty dependency array

  // Initial fetch
  useEffect(() => {
    setLoading(true);
    fetchScenarios();
  }, [fetchScenarios]);

  // Handler for successful form submission
  const handleAddSuccess = useCallback(() => {
    setShowAddForm(false);
    fetchScenarios(); // Refresh the list
  }, [fetchScenarios]);

  return (
    <div>
      <h2>Scenarios</h2>

      {error && <div style={{ color: 'red', marginBottom: '10px' }}>Error: {error}</div>}

      {!showAddForm && (
        <button onClick={() => setShowAddForm(true)} style={{ marginBottom: '15px' }} disabled={loading}>
          Add New Scenario
        </button>
      )}

      {showAddForm && (
        <ScenarioMasterForm
          onSubmitSuccess={handleAddSuccess}
          onCancel={() => setShowAddForm(false)}
        />
      )}

      {/* Display the list */}
      {(loading && scenarios.length === 0) ? (
        <div>Loading scenarios...</div>
      ) : (
        <ScenarioMasterList scenarios={scenarios} />
      )}
       {loading && scenarios.length > 0 && <div style={{marginTop: '10px', fontStyle: 'italic'}}>Refreshing...</div>}

    </div>
  );
}

export default ScenariosPage;