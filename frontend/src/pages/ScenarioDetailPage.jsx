// frontend/src/pages/ScenarioDetailPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import ScenarioValueForm from '../components/ScenarioValueForm';

const API_URL = 'http://127.0.0.1:8000';

function ScenarioDetailPage() {
  const { scenarioId } = useParams();
  const [scenarioMaster, setScenarioMaster] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showForm, setShowForm] = useState(false); // Unified state for showing form
  const [editingValue, setEditingValue] = useState(null); // State for value being edited

  // Memoized fetch function
  const fetchScenarioDetails = useCallback(async () => {
    if (!scenarioId) return;
    if (!scenarioMaster) setLoading(true); // Only show full load initially
    setError(null);
    console.log(`Workspaceing details for scenario ID: ${scenarioId}`);
    try {
        const response = await axios.get(`${API_URL}/scenarios/${scenarioId}`);
        setScenarioMaster(response.data);
        console.log("Fetched scenario details:", response.data);
    } catch (err) {
        console.error(`Error fetching scenario ${scenarioId}:`, err);
        setError(err.response?.data?.detail || err.message || 'Failed to load scenario details');
    } finally {
        setLoading(false);
    }
  }, [scenarioId, scenarioMaster]); // Include scenarioMaster to avoid resetting loading unnecessarily

  // Fetch on initial load or if scenarioId changes
  useEffect(() => {
      fetchScenarioDetails();
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scenarioId]); // Rerun only if scenarioId changes


  // --- Handlers ---
  const handleFormSuccess = useCallback(() => {
      setShowForm(false); // Hide form
      setEditingValue(null); // Reset editing state
      fetchScenarioDetails(); // Re-fetch details
  }, [fetchScenarioDetails]);

  const handleCancelForm = () => {
      setShowForm(false);
      setEditingValue(null);
  };

  const handleEditClick = (scenarioValue) => {
      setEditingValue(scenarioValue); // Set the value to edit
      setShowForm(true); // Show the form
  };

  const handleDeleteClick = async (formulaId) => {
      if (window.confirm(`Are you sure you want to delete the value for Formula ID ${formulaId} from this scenario?`)) {
          console.log(`Deleting scenario value for scenario ${scenarioId}, formula ${formulaId}`);
          try {
              await axios.delete(`${API_URL}/scenarios/${scenarioId}/values/${formulaId}`);
              fetchScenarioDetails(); // Refresh list on success
          } catch (err) {
              console.error("Error deleting scenario value:", err);
              setError(err.response?.data?.detail || err.message || 'Failed to delete scenario value');
              // Display error more prominently if needed
          }
      }
  };
  // ---------------


  if (loading) return <div>Loading scenario details...</div>;
  if (error && !scenarioMaster) return <div style={{ color: 'red' }}>Error: {error}</div>; // Show error only if load failed
  if (!scenarioMaster) return <div>Scenario not found.</div>;

  return (
    <div>
      <h2>Scenario: {scenarioMaster.name} (ID: {scenarioMaster.scenarioid})</h2>
      <p>Date: {scenarioMaster.date}</p>
      <p>Remarks: {scenarioMaster.remarks || 'N/A'}</p>
      <p>Status: {scenarioMaster.active ? 'Active' : 'Inactive'}</p>

      <hr style={{margin: "15px 0"}} />

      <h4>Values Modified in this Scenario:</h4>

      {/* Show error from add/edit/delete if fetch was ok */}
      {error && <div style={{ color: 'red' }}>Error: {error}</div>}

      {/* --- Add Value Button --- */}
      {!showForm && (
           <button onClick={() => { setEditingValue(null); setShowForm(true); }} style={{marginBottom: '10px'}}>
               Add Value to Scenario
           </button>
      )}
      {/* ------------------------ */}

      {/* --- Conditionally render Form for Add or Edit --- */}
      {showForm && (
          <ScenarioValueForm
              scenarioId={scenarioMaster.scenarioid}
              initialData={editingValue} // Pass data if editing, null if adding
              isEditing={editingValue !== null} // Pass editing flag
              onSubmitSuccess={handleFormSuccess}
              onCancel={handleCancelForm}
          />
      )}
      {/* ----------------------------------------------- */}


      {scenarioMaster.scenario_values.length === 0 ? (
          <p>No specific values are defined in this scenario yet.</p>
      ) : (
          <table border="1" style={{ borderCollapse: 'collapse', width: 'auto', marginTop: '10px' }}>
            <thead>
                <tr>
                    <th style={{ padding: '5px' }}>Formula ID</th>
                    <th style={{ padding: '5px' }}>Value</th>
                    <th style={{ padding: '5px' }}>Active</th>
                    <th style={{ padding: '5px' }}>Actions</th>
                </tr>
            </thead>
            <tbody>
                {scenarioMaster.scenario_values.map((sv) => (
                    <tr key={`${sv.scenarioid}-${sv.formulaid}`}>
                        <td style={{ padding: '5px' }}>{sv.formulaid}</td>
                        <td style={{ padding: '5px' }}>{sv.value}</td>
                        <td style={{ padding: '5px', textAlign: 'center' }}>{sv.active ? 'Yes' : 'No'}</td>
                        <td style={{ padding: '5px' }}>
                            {/* --- Enable Buttons and Add Handlers --- */}
                            <button onClick={() => handleEditClick(sv)}>Edit</button>
                            <button onClick={() => handleDeleteClick(sv.formulaid)} style={{marginLeft: '5px'}}>Delete</button>
                            {/* -------------------------------------- */}
                        </td>
                    </tr>
                ))}
            </tbody>
          </table>
      )}
       <div style={{marginTop: '20px'}}>
           <Link to="/scenarios">Back to Scenarios List</Link>
       </div>
    </div>
  );
}

export default ScenarioDetailPage;