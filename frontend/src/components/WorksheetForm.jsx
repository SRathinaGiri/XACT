// frontend/src/components/WorksheetForm.jsx
import React, { useState, useMemo } from 'react';
import axios from 'axios';
import Select from 'react-select'; // <-- Ensure this import is present

const API_URL = 'http://127.0.0.1:8000';

// Accept allWorksheets list as a prop
function WorksheetForm({ allWorksheets = [], onSubmitSuccess, onCancel }) {
  // State for form inputs
  const [sheetName, setSheetName] = useState('');
  const [sheetDesc, setSheetDesc] = useState('');
  // Store the selected parent option { value: id, label: name }
  // Default to the Root option
  const [selectedParent, setSelectedParent] = useState({ value: 0, label: '(Root Level)' });

  // State for handling submission process and errors
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  // Prepare options for react-select
  const parentSheetOptions = useMemo(() => {
    const options = [{ value: 0, label: '(Root Level)' }];
    allWorksheets.forEach(sheet => {
      options.push({ value: sheet.sheetid, label: sheet.sheetname });
    });
    return options;
  }, [allWorksheets]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);

    if (!sheetName.trim()) {
      setError('Sheet Name is required.');
      return;
    }

    // Parent ID comes from the selectedParent state now
    const parentIdNum = selectedParent ? selectedParent.value : 0;

    const worksheetData = {
      sheetname: sheetName.trim(),
      sheetdesc: sheetDesc.trim(),
      parentsheetid: parentIdNum,
    };

    setIsSubmitting(true);

    try {
      const response = await axios.post(`${API_URL}/worksheets/`, worksheetData);
      console.log('Worksheet created:', response.data);
      onSubmitSuccess(); // Call parent callback
      // Reset form
      setSheetName('');
      setSheetDesc('');
      setSelectedParent({ value: 0, label: '(Root Level)' }); // Reset select
    } catch (err) {
      console.error('Error creating worksheet:', err);
      setError(err.response?.data?.detail || err.message || 'Failed to create worksheet.');
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handler for react-select change
  const handleParentChange = (selectedOption) => {
      // If selection is cleared (selectedOption is null), default back to root
      setSelectedParent(selectedOption || { value: 0, label: '(Root Level)' });
  };

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '15px', marginBottom: '15px' }}>
      <h4>Create New Worksheet</h4>
      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="sheetname" style={{ display: 'inline-block', width: '100px'}}>Name: </label>
          <input
            type="text"
            id="sheetname"
            value={sheetName}
            onChange={(e) => setSheetName(e.target.value)}
            required
            style={{width: "calc(100% - 110px)"}}
          />
        </div>
        <div style={{ marginTop: '10px' }}>
          <label htmlFor="sheetdesc" style={{ display: 'inline-block', width: '100px'}}>Description: </label>
          <input
            type="text"
            id="sheetdesc"
            value={sheetDesc}
            onChange={(e) => setSheetDesc(e.target.value)}
            style={{width: "calc(100% - 110px)"}}
          />
        </div>
        <div style={{ marginTop: '10px' }}>
          {/* --- This is the react-select component --- */}
          <label htmlFor="parentid" style={{ display: 'inline-block', width: '100px'}}>Parent Sheet: </label>
          <Select
            id="parentid" // Use htmlFor with id for accessibility
            options={parentSheetOptions}
            value={selectedParent} // Controlled component value
            onChange={handleParentChange} // Handler for selection changes
            isClearable={true} // Allow user to clear selection (defaults to Root)
            isSearchable={true} // Allow typing to filter
            placeholder="Select parent or leave for root..."
            styles={{ // Basic inline styling - adjust as needed
                 container: (provided) => ({ ...provided, display: 'inline-block', width: 'calc(100% - 110px)'}),
             }}
          />
          {/* --- End of react-select component --- */}
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? 'Creating...' : 'Create Worksheet'}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default WorksheetForm;