// frontend/src/components/FormulaList.jsx
import React from 'react';
// Removed useState, useEffect, axios imports

// Added onEdit, onDelete props
function FormulaList({ formulas, loading, error, onEdit, onDelete }) {

  if (loading) {
    return <div>Loading formulas...</div>;
  }

  // Keep error display in parent component (WorksheetDetailPage) for clarity
  // if (error) {
  //   return <div style={{ color: 'red' }}>Error loading formulas: {error}</div>;
  // }

  return (
    <div style={{ marginTop: '20px', borderTop: '1px solid #ccc', paddingTop: '10px' }}>
      <h4>Formulas in this Sheet:</h4>
      {formulas.length === 0 ? (
        <p>No formulas found for this sheet.</p>
      ) : (
        <table border="1" style={{ borderCollapse: 'collapse', width: '100%' }}>
          <thead>
            <tr>
              <th>ID</th>
              <th>Order</th>
              <th>Label</th>
              <th>Value / Formula</th>
              <th>Result</th>
              <th>Remarks</th>
              <th>Tags</th>
              <th>Flags</th>
              <th>Actions</th> {/* <-- New Actions column */}
            </tr>
          </thead>
          <tbody>
            {formulas.map((formula) => (
              <tr key={formula.formulaid}>
                <td>{formula.formulaid}</td>
                <td>{formula.roworder}</td>
                <td>{formula.label?.name || 'N/A'}</td>
                <td>
                  {formula.formula_string !== null
                    ? <code style={{whiteSpace: 'pre-wrap'}}>{formula.formula_string}</code>
                    : (formula.value_entry?.value !== undefined ? formula.value_entry.value : 'N/A')
                  }
                </td>
                <td>
                  {formula.result_entry?.value !== undefined ? formula.result_entry.value : ''}
                </td>
                <td>{formula.remarks}</td>
                <td>
                  {formula.tags?.map(tag => tag.tag).join(', ') || ''}
                </td>
                <td>
                  {formula.is_public ? 'P ' : ''}
                  {formula.is_output ? 'O' : ''}
                </td>
                {/* --- NEW: Action Buttons --- */}
                <td style={{ padding: '5px', whiteSpace: 'nowrap' }}>
                  <button onClick={() => onEdit(formula)} disabled={!onEdit}>
                      Edit
                  </button>
                  <button onClick={() => onDelete(formula.formulaid)} disabled={!onDelete} style={{marginLeft: '5px'}}>
                      Delete
                  </button>
                </td>
                {/* -------------------------- */}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default FormulaList;