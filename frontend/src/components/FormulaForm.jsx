// frontend/src/components/FormulaForm.jsx
import React, { useState, useEffect, useMemo } from 'react';
import axios from 'axios';
import Select from 'react-select';

const API_URL = 'http://127.0.0.1:8000';

function FormulaForm({
    sheetId,
    initialData,
    isEditing,
    allFormats = [],
    allTags = [],
    onSubmitSuccess,
    onCancel
}) {
  // State for form inputs
  const [labelName, setLabelName] = useState('');
  const [isFormulaType, setIsFormulaType] = useState(false);
  const [formulaString, setFormulaString] = useState('');
  const [valueStr, setValueStr] = useState('');
  const [remarks, setRemarks] = useState('');
  const [selectedFormat, setSelectedFormat] = useState(null);
  const [selectedTags, setSelectedTags] = useState([]);
  const [isPublic, setIsPublic] = useState(false);
  const [isOutput, setIsOutput] = useState(false);
  const [rowOrderStr, setRowOrderStr] = useState('');

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  // --- Prepare options for react-select ---
  const formatOptions = useMemo(() => {
    return allFormats.map(f => ({ value: f.formatid, label: f.formatstring }));
  }, [allFormats]);

  const tagOptions = useMemo(() => {
    return allTags.map(t => ({ value: t.tagid, label: t.tag }));
  }, [allTags]);
  // ---------------------------------------

  // --- Effect to pre-fill form when editing ---
  useEffect(() => {
    const defaultFormatOption = formatOptions.find(f => f.value === 1) || null; // Find default format #1

    if (isEditing && initialData) {
      console.log("Populating form with initialData:", initialData);
      setLabelName(initialData.label?.name || '');
      setIsFormulaType(initialData.formula_string !== null);
      setFormulaString(initialData.formula_string || '');
      setValueStr(initialData.value_entry?.value !== undefined && initialData.value_entry?.value !== null ? String(initialData.value_entry.value) : '');
      setRemarks(initialData.remarks || '');
      // Find the format option object matching the initialData.formatid
      const initialFormat = formatOptions.find(opt => opt.value === initialData.formatid);
      setSelectedFormat(initialFormat || defaultFormatOption); // Fallback to default if initial invalid
      // Find the tag option objects matching the initialData.tags
      const initialTags = initialData.tags
          ? tagOptions.filter(opt => initialData.tags.some(tag => tag.tagid === opt.value))
          : [];
      setSelectedTags(initialTags);
      setIsPublic(initialData.is_public || false);
      setIsOutput(initialData.is_output || false);
      setRowOrderStr(initialData.roworder !== undefined ? String(initialData.roworder) : '');

    } else {
      // Reset form for adding
      setLabelName('');
      setIsFormulaType(false);
      setFormulaString('');
      setValueStr('');
      setRemarks('');
      setSelectedFormat(defaultFormatOption); // Set default format
      setSelectedTags([]);
      setIsPublic(false);
      setIsOutput(false);
      setRowOrderStr(''); // Clear row order for adding
    }
  }, [isEditing, initialData, formatOptions, tagOptions]); // Rerun if edit state changes or options load
  // -------------------------------------------------

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);

    // --- Validation ---
    if (!labelName.trim()) { setError('Label Name is required.'); return; }
    if (isFormulaType && !formulaString.trim()) { setError('Formula String cannot be empty.'); return; }
    if (!isFormulaType && valueStr.trim() === '') { setError('Value cannot be empty.'); return; }
    if (!isEditing && !selectedFormat) { setError('Format must be selected.'); return;} // Require on create
    if (isEditing && !rowOrderStr.trim()) { setError('Row Order is required when editing.'); return;}

    // --- Prepare Payload ---
    const parsedValue = !isFormulaType ? parseFloat(valueStr) : null;
    const finalFormulaString = isFormulaType ? formulaString.trim() : null;

    if (!isFormulaType && valueStr.trim() !== '' && isNaN(parsedValue)) { setError('Invalid number entered for Value.'); return; }

    const tagIds = selectedTags ? selectedTags.map(tag => tag.value) : [];

    let payload;
    if (isEditing) {
      // Payload for PUT (schemas.FormulaMasterUpdate)
      const parsedRowOrder = parseInt(rowOrderStr, 10);
      if(isNaN(parsedRowOrder)) { setError('Row Order must be a number.'); return; }

      payload = {
          roworder: parsedRowOrder,
          remarks: remarks.trim(),
          formatid: selectedFormat ? selectedFormat.value : null, // Send selected format ID
          label_name: labelName.trim(),
          formula_string: finalFormulaString,
          value: parsedValue,
          // --- Include Flags in PUT Payload ---
          is_public: isPublic,
          is_output: isOutput,
          // ------------------------------------
          // TODO: Add tag_ids later if needed for update
      };
       // Optional: Only send changed values (more complex state tracking needed)

    } else {
       // Payload for POST (schemas.FormulaMasterCreate)
       payload = {
           sheetid: sheetId,
           // roworder auto-calculated by backend
           label_name: labelName.trim(),
           formatid: selectedFormat ? selectedFormat.value : 0, // Use selected or default
           formula_string: finalFormulaString,
           value: parsedValue,
           remarks: remarks.trim(),
           is_public: isPublic,
           is_output: isOutput,
           tag_ids: tagIds,
       };
    }

    setIsSubmitting(true);

    try {
      let response;
      if (isEditing) {
        console.log(`Updating formula ${initialData.formulaid}:`, payload);
        response = await axios.put(`${API_URL}/formulas/${initialData.formulaid}`, payload);
        console.log('Formula updated:', response.data);
      } else {
        console.log("Submitting formula data:", payload);
        response = await axios.post(`${API_URL}/formulas/`, payload);
        console.log('Formula created:', response.data);
      }
      onSubmitSuccess(); // Notify parent
      // Resetting form is handled by useEffect when initialData becomes null after success
    } catch (err) {
      console.error(`Error ${isEditing ? 'updating' : 'creating'} formula:`, err);
      setError(err.response?.data?.detail || err.message || `Failed to ${isEditing ? 'update' : 'create'} formula.`);
    } finally {
      setIsSubmitting(false);
    }
  };

  // Handlers for select changes
  const handleFormatChange = (selectedOption) => setSelectedFormat(selectedOption);
  const handleTagsChange = (selectedOptions) => setSelectedTags(selectedOptions || []);

  return (
    <div style={{ border: '1px solid grey', padding: '15px', marginTop: '15px', marginBottom: '15px' }}>
      <h4>{isEditing ? `Edit Formula (ID: ${initialData?.formulaid})` : 'Create New Formula/Value'}</h4>
      <form onSubmit={handleSubmit}>
        {/* Label Name */}
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="labelName" style={{ display: 'inline-block', width: '100px'}}>Label Name:* </label>
          <input type="text" id="labelName" value={labelName} onChange={(e) => setLabelName(e.target.value)} required style={{width: "calc(100% - 110px)"}}/>
        </div>

        {/* Type Selection */}
        <div style={{ marginBottom: '10px' }}>
          <span style={{ display: 'inline-block', width: '100px'}}>Type:</span>
          <label style={{ marginLeft: '10px' }}>
            <input type="radio" name="formulaType" checked={!isFormulaType} onChange={() => setIsFormulaType(false)} /> Value
          </label>
          <label style={{ marginLeft: '15px' }}>
            <input type="radio" name="formulaType" checked={isFormulaType} onChange={() => setIsFormulaType(true)} /> Formula
          </label>
        </div>

        {/* Value Input (Conditional) */}
        {!isFormulaType && (
          <div style={{ marginBottom: '10px' }}>
            <label htmlFor="value" style={{ display: 'inline-block', width: '100px'}}>Value:* </label>
            <input type="number" step="any" id="value" value={valueStr} onChange={(e) => setValueStr(e.target.value)} required={!isFormulaType} style={{width: "calc(100% - 110px)"}}/>
          </div>
        )}

        {/* Formula String Input (Conditional) */}
        {isFormulaType && (
          <div style={{ marginBottom: '10px' }}>
            <label htmlFor="formulaString" style={{ display: 'inline-block', width: '100px', verticalAlign: 'top'}}>Formula:* </label>
            <textarea id="formulaString" value={formulaString} onChange={(e) => setFormulaString(e.target.value)} required={isFormulaType} rows={3} style={{width: "calc(100% - 110px)", verticalAlign: "top"}} placeholder="e.g., =[Inputs.Cost A] + [Inputs.Cost B]" />
          </div>
        )}

        {/* Row Order (Only shown/editable when editing) */}
        {isEditing && (
             <div style={{ marginBottom: '10px' }}>
                <label htmlFor="rowOrder" style={{ display: 'inline-block', width: '100px'}}>Row Order:* </label>
                <input type="number" id="rowOrder" value={rowOrderStr} onChange={(e) => setRowOrderStr(e.target.value)} required={isEditing} style={{width: "80px"}}/>
             </div>
        )}

        {/* Remarks */}
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="remarks" style={{ display: 'inline-block', width: '100px'}}>Remarks: </label>
          <input type="text" id="remarks" value={remarks} onChange={(e) => setRemarks(e.target.value)} style={{width: "calc(100% - 110px)"}}/>
        </div>

        {/* Format Select */}
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="formatId" style={{ display: 'inline-block', width: '100px'}}>Format: </label>
          <Select id="formatId" options={formatOptions} value={selectedFormat} onChange={handleFormatChange} isClearable={false} isSearchable={true} placeholder="Select format..." styles={{ container: (provided) => ({ ...provided, display: 'inline-block', width: 'calc(100% - 110px)'}) }}/>
        </div>

        {/* Tags Multi-Select */}
        <div style={{ marginBottom: '10px' }}>
          <label htmlFor="tagIds" style={{ display: 'inline-block', width: '100px'}}>Tags: </label>
          <Select id="tagIds" isMulti options={tagOptions} value={selectedTags} onChange={handleTagsChange} isClearable={true} isSearchable={true} placeholder="Select tags..." closeMenuOnSelect={false} styles={{ container: (provided) => ({ ...provided, display: 'inline-block', width: 'calc(100% - 110px)'}) }}/>
        </div>

        {/* Flags */}
        <div style={{ marginBottom: '10px' }}>
          <span style={{ display: 'inline-block', width: '100px'}}>Flags:</span>
          <label style={{ marginLeft: '10px', marginRight: '15px' }}>
            <input type="checkbox" checked={isPublic} onChange={(e) => setIsPublic(e.target.checked)} /> Public
          </label>
          <label>
            <input type="checkbox" checked={isOutput} onChange={(e) => setIsOutput(e.target.checked)} /> Output (Report)
          </label>
        </div>

        {error && <div style={{ color: 'red', marginTop: '10px' }}>Error: {error}</div>}

        <div style={{ marginTop: '15px' }}>
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? (isEditing ? 'Saving...' : 'Creating...') : (isEditing ? 'Save Changes' : 'Create Formula Entry')}
          </button>
          <button type="button" onClick={onCancel} style={{ marginLeft: '10px' }} disabled={isSubmitting}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default FormulaForm;