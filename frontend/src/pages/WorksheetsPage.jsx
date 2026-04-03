// frontend/src/pages/WorksheetsPage.jsx
import React, { useState, useEffect, useMemo, useCallback } from 'react';
import axios from 'axios';
import { buildWorksheetTree } from '../utils/treeUtils';
import WorksheetTreeNode from '../components/WorksheetTreeNode';
import WorksheetForm from '../components/WorksheetForm';

const API_URL = 'http://127.0.0.1:8000';

function WorksheetsPage() {
  const [allWorksheets, setAllWorksheets] = useState([]);
  const [loading, setLoading] = useState(true); // Still useful for initial load indication
  const [error, setError] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);

  // --- Refactored fetch function ---
  const fetchAllWorksheets = useCallback(async () => {
    // Don't set loading=true here, handle it before calling
    setError(null);
    console.log("Fetching worksheets...");
    try {
      const response = await axios.get(`${API_URL}/worksheets/`, {
          params: { limit: 1000 } // Adjust limit as needed
      });
      setAllWorksheets(response.data || []);
      console.log("Worksheets fetched.", response.data);
    } catch (err) {
      console.error("Error fetching all worksheets:", err);
      setError(err.message || 'Failed to fetch worksheets');
      setAllWorksheets([]); // Clear data on error
    } finally {
      // --- FIX: Always set loading to false after fetch attempt ---
      setLoading(false);
      // -----------------------------------------------------------
    }
    // --- FIX: Remove 'loading' from dependency array ---
  }, []); // Empty dependency array means function is created only once
  // --------------------------------------------------

  // --- Fetch data initially on mount ---
  useEffect(() => {
    setLoading(true); // Set loading true before initial fetch
    fetchAllWorksheets();
  }, [fetchAllWorksheets]); // Depend on the memoized fetch function

  // Build tree structure using useMemo
  const worksheetTree = useMemo(() => buildWorksheetTree(allWorksheets), [allWorksheets]);

  // --- Handler for successful form submission ---
  const handleAddSuccess = useCallback(() => {
    setShowAddForm(false);
    setLoading(true); // Set loading before fetching new list after add
    fetchAllWorksheets();
  }, [fetchAllWorksheets]); // Depend on fetchAllWorksheets

  // --- Render Logic ---
  // Show initial loading indicator
  if (loading && allWorksheets.length === 0) {
    return <div>Loading worksheets...</div>;
  }

  // Show error if initial load failed
  if (error && allWorksheets.length === 0) {
    return <div style={{ color: 'red' }}>Error loading worksheets: {error}</div>;
  }

  return (
    <div>
      <h2>Worksheets (Tree View)</h2>

      {/* Show non-blocking error if refresh fails */}
      {error && <div style={{ color: 'red', marginBottom: '10px' }}>Error refreshing worksheets: {error}</div>}

      {!showAddForm && (
        <button onClick={() => setShowAddForm(true)} style={{ marginBottom: '15px' }} disabled={loading}>
          {/* Disable button while loading to prevent issues */}
          Add New Worksheet
        </button>
      )}

      {showAddForm && (
        <WorksheetForm
          allWorksheets={allWorksheets}
          onSubmitSuccess={handleAddSuccess}
          onCancel={() => setShowAddForm(false)}
        />
      )}

      {/* Render the tree (or message if empty/still loading after initial screen) */}
      {worksheetTree.length === 0 && !loading ? (
        <p>No worksheets found or failed to load.</p>
      ) : (
        <div>
          {worksheetTree.map(rootNode => (
            <WorksheetTreeNode key={rootNode.id} node={rootNode} />
          ))}
        </div>
      )}
       {/* Optionally show a subtle loading indicator during refresh */}
       {loading && <div style={{marginTop: '10px', fontStyle: 'italic'}}>Refreshing...</div>}
    </div>
  );
}

export default WorksheetsPage;