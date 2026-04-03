// frontend/src/components/WorksheetTreeNode.jsx
import React, { useState } from 'react'; // <-- Import useState
import { Link } from 'react-router-dom';

// Basic styling for indentation and toggle button
const nodeStyle = {
  marginLeft: '20px',
  paddingTop: '3px',
  paddingBottom: '3px',
  lineHeight: '1.5em', // Adjust for better alignment
};

const toggleStyle = {
  cursor: 'pointer',
  marginRight: '5px',
  display: 'inline-block',
  width: '1em', // Reserve space even if no button
  textAlign: 'center',
  fontWeight: 'bold',
};

function WorksheetTreeNode({ node }) {
  // --- NEW: State for expansion ---
  // Start with nodes collapsed by default (isExpanded = false)
  const [isExpanded, setIsExpanded] = useState(false);
  // -----------------------------

  // --- NEW: Handler to toggle expansion ---
  const handleToggle = () => {
    setIsExpanded(!isExpanded);
  };
  // ------------------------------------

  // Determine if this node has children
  const hasChildren = node.children && node.children.length > 0;

  return (
    <div style={nodeStyle}>
      {/* --- NEW: Toggle Button --- */}
      <span style={toggleStyle} onClick={hasChildren ? handleToggle : undefined}>
        {/* Show button only if there are children */}
        {hasChildren ? (isExpanded ? '-' : '+') : ''}
      </span>
      {/* -------------------------- */}

      {/* Link to the worksheet detail page */}
      <Link to={`/worksheets/${node.id}`}>
        {node.name} (ID: {node.id})
      </Link>

      {/* --- NEW: Conditionally render children --- */}
      {/* Only render children div if node is expanded AND has children */}
      {isExpanded && hasChildren && (
        <div>
          {node.children.map(childNode => (
            <WorksheetTreeNode key={childNode.id} node={childNode} />
          ))}
        </div>
      )}
      {/* ---------------------------------------- */}
    </div>
  );
}

export default WorksheetTreeNode;