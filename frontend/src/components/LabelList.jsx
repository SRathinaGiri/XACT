// frontend/src/components/LabelList.jsx
import React from 'react';

function LabelList({ labels }) { // Receive labels array as a prop
  if (!labels || labels.length === 0) {
    return <p>No labels found.</p>;
  }

  return (
    <div>
      <h4>Existing Labels:</h4>
      <table border="1" style={{ borderCollapse: 'collapse', width: 'auto' }}>
        <thead>
          <tr>
            <th style={{ padding: '5px' }}>ID</th>
            <th style={{ padding: '5px' }}>Name</th>
          </tr>
        </thead>
        <tbody>
          {labels.map((label) => (
            <tr key={label.labelid}>
              <td style={{ padding: '5px' }}>{label.labelid}</td>
              <td style={{ padding: '5px' }}>{label.name}</td>
              {/* Add Edit/Delete buttons here later */}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default LabelList;