// frontend/src/components/ScenarioMasterList.jsx
import React from 'react';
import { Link } from 'react-router-dom'; // <-- Import Link

function ScenarioMasterList({ scenarios }) {
  if (!scenarios || scenarios.length === 0) {
    return <p>No scenarios found.</p>;
  }

  return (
    <div>
      <h4>Existing Scenarios:</h4>
      <table border="1" style={{ borderCollapse: 'collapse', width: 'auto' }}>
        <thead>
          <tr>
            <th style={{ padding: '5px' }}>ID</th>
            <th style={{ padding: '5px' }}>Name</th>
            <th style={{ padding: '5px' }}>Date</th>
            <th style={{ padding: '5px' }}>Remarks</th>
            <th style={{ padding: '5px' }}>Active</th>
            {/* Add Actions column later */}
          </tr>
        </thead>
        <tbody>
          {scenarios.map((scenario) => (
            <tr key={scenario.scenarioid}>
              <td style={{ padding: '5px' }}>{scenario.scenarioid}</td>
              {/* --- Wrap name in Link --- */}
              <td style={{ padding: '5px' }}>
                <Link to={`/scenarios/${scenario.scenarioid}`}>
                  {scenario.name}
                </Link>
              </td>
              {/* ------------------------- */}
              <td style={{ padding: '5px' }}>{scenario.date}</td>
              <td style={{ padding: '5px' }}>{scenario.remarks}</td>
              <td style={{ padding: '5px', textAlign: 'center' }}>{scenario.active ? 'Yes' : 'No'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default ScenarioMasterList;