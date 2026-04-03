// frontend/src/pages/WorksheetDetailPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import FormulaList from '../components/FormulaList';
import FormulaForm from '../components/FormulaForm';

const API_URL = 'http://127.0.0.1:8000';

function WorksheetDetailPage() {
  const { sheetId } = useParams();
  const sheetIdNum = parseInt(sheetId, 10); // Ensure we have a number

  const [worksheet, setWorksheet] = useState(null);
  const [formulas, setFormulas] = useState([]);
  const [allFormats, setAllFormats] = useState([]);
  const [allTags, setAllTags] = useState([]);
  const [loading, setLoading] = useState({ details: true, formulas: true, formats: true, tags: true });
  const [error, setError] = useState({ details: null, formulas: null, formats: null, tags: null });
  const [showForm, setShowForm] = useState(false); // Unified state for form visibility
  const [editingFormula, setEditingFormula] = useState(null); // State for formula being edited

  // --- Fetching Functions ---
  const fetchWorksheetDetails = useCallback(async () => {
    if (!sheetIdNum) return;
    setLoading(prev => ({...prev, details: true})); setError(prev => ({...prev, details: null}));
    try {
        const response = await axios.get(`${API_URL}/worksheets/${sheetIdNum}`);
        setWorksheet(response.data);
    } catch (err) { setError(prev => ({...prev, details: err.message || `Failed to load worksheet ${sheetIdNum}`})); console.error("Error fetching worksheet details:", err); }
    finally { setLoading(prev => ({...prev, details: false})); }
  }, [sheetIdNum]);

  const fetchFormulas = useCallback(async () => {
    if (!sheetIdNum) return;
    setLoading(prev => ({...prev, formulas: true})); setError(prev => ({...prev, formulas: null}));
    console.log(`Workspaceing formulas for sheet ID: ${sheetIdNum}`);
    try {
        const response = await axios.get(`${API_URL}/formulas/`, { params: { sheet_id: sheetIdNum, limit: 1000 } });
        setFormulas(response.data || []);
        console.log(`Workspaceed formulas for sheet ${sheetIdNum}:`, response.data);
    } catch (err) { console.error(`Error fetching formulas for sheet ${sheetIdNum}:`, err); setError(prev => ({...prev, formulas: err.message || `Failed to fetch formulas for sheet ${sheetIdNum}`})); setFormulas([]); }
    finally { setLoading(prev => ({...prev, formulas: false})); }
  }, [sheetIdNum]);

  const fetchFormats = useCallback(async () => {
    setLoading(prev => ({...prev, formats: true})); setError(prev => ({...prev, formats: null}));
    try {
        const response = await axios.get(`${API_URL}/formats/`, { params: { limit: 1000 } });
        setAllFormats(response.data || []);
    } catch (err) { console.error("Error fetching formats:", err); setError(prev => ({...prev, formats: err.message || 'Failed to fetch formats'})); }
    finally { setLoading(prev => ({...prev, formats: false})); }
  }, []);

  const fetchTags = useCallback(async () => {
    setLoading(prev => ({...prev, tags: true})); setError(prev => ({...prev, tags: null}));
    try {
        const response = await axios.get(`${API_URL}/tags/`, { params: { limit: 1000 } });
        setAllTags(response.data || []);
    } catch (err) { console.error("Error fetching tags:", err); setError(prev => ({...prev, tags: err.message || 'Failed to fetch tags'})); }
    finally { setLoading(prev => ({...prev, tags: false})); }
  }, []);

  // --- Initial Data Fetching ---
  useEffect(() => {
      fetchWorksheetDetails();
      fetchFormulas();
      fetchFormats();
      fetchTags();
  // Need to include sheetIdNum as it drives fetches, but functions are memoized
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sheetIdNum]);

  // --- Handlers ---
  const handleFormSuccess = useCallback(() => {
      setShowForm(false);
      setEditingFormula(null); // Reset editing state
      fetchFormulas(); // Refresh formula list
  }, [fetchFormulas]);

  const handleCancelForm = () => {
      setShowForm(false);
      setEditingFormula(null);
  };

  const handleEditFormula = (formulaToEdit) => {
      console.log("Editing formula:", formulaToEdit);
      setEditingFormula(formulaToEdit); // Set the formula data
      setShowForm(true); // Show the form
  };

  const handleDeleteFormula = useCallback(async (formulaIdToDelete) => {
      if (window.confirm(`Are you sure you want to delete Formula ID ${formulaIdToDelete}?`)) {
          console.log(`Deleting formula ${formulaIdToDelete}`);
          setError(prev => ({...prev, formulas: null})); // Clear previous formula errors
          try {
              await axios.delete(`${API_URL}/formulas/${formulaIdToDelete}`);
              fetchFormulas(); // Refresh list on success
          } catch (err) {
              console.error("Error deleting formula:", err);
              setError(prev => ({...prev, formulas: err.response?.data?.detail || err.message || 'Failed to delete formula'}));
          }
      }
  }, [fetchFormulas]);


  // --- Render Logic ---
  const isLoadingAny = loading.details || loading.formulas || loading.formats || loading.tags;

  if (loading.details && !worksheet) return <div>Loading worksheet details...</div>;
  if (error.details && !worksheet) return <div style={{ color: 'red' }}>Error: {error.details}</div>;
  if (!worksheet) return <div>Worksheet not found or failed to load.</div>;

  return (
    <div>
      <h2>Worksheet: {worksheet.sheetname} (ID: {sheetId})</h2>
      <p>Description: {worksheet.sheetdesc || 'N/A'}</p>
      <p>Parent ID: {worksheet.parentsheetid}</p>

      <hr style={{margin: "20px 0"}}/>

      <h3>Formulas</h3>
      {/* Display non-blocking errors */}
      {error.formulas && <div style={{ color: 'red' }}>Error loading formulas: {error.formulas}</div>}
      {error.formats && <div style={{ color: 'red' }}>Error loading formats: {error.formats}</div>}
      {error.tags && <div style={{ color: 'red' }}>Error loading tags: {error.tags}</div>}


      {!showForm && (
          <button onClick={() => { setEditingFormula(null); setShowForm(true); }} style={{marginBottom: '10px'}} disabled={isLoadingAny}>
              Add New Formula/Value
          </button>
      )}
      {showForm && (
          <FormulaForm
              sheetId={sheetIdNum}
              initialData={editingFormula} // Pass data if editing
              isEditing={editingFormula !== null} // Pass editing flag
              allFormats={allFormats} // Pass lookup data
              allTags={allTags}       // Pass lookup data
              onSubmitSuccess={handleFormSuccess}
              onCancel={handleCancelForm}
           />
      )}

      {/* Pass loading state related to formulas only */}
      <FormulaList
        formulas={formulas}
        loading={loading.formulas}
        error={null} // Error shown above
        onEdit={handleEditFormula} // Pass edit handler
        onDelete={handleDeleteFormula} // Pass delete handler
      />

       <div style={{marginTop: '20px'}}>
           <Link to="/worksheets">Back to Worksheets List</Link>
       </div>
    </div>
  );
}

export default WorksheetDetailPage;