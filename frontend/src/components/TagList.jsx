// frontend/src/components/TagList.jsx
import React from 'react';

function TagList({ tags }) { // Receive tags array as a prop
  if (!tags || tags.length === 0) {
    return <p>No tags found.</p>;
  }

  return (
    <div>
      <h4>Existing Tags:</h4>
      <table border="1" style={{ borderCollapse: 'collapse', width: 'auto' }}>
        <thead>
          <tr>
            <th style={{ padding: '5px' }}>ID</th>
            <th style={{ padding: '5px' }}>Tag Name</th>
          </tr>
        </thead>
        <tbody>
          {tags.map((tag) => (
            <tr key={tag.tagid}>
              <td style={{ padding: '5px' }}>{tag.tagid}</td>
              <td style={{ padding: '5px' }}>{tag.tag}</td>
              {/* Add Edit/Delete buttons here later */}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default TagList;