// frontend/src/components/WorksheetList.jsx
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom'; // <-- Import Link

// Define the backend API URL (make sure backend is running)
const API_URL = 'http://127.0.0.1:8000'; // Default FastAPI port

function WorksheetList() {
  // State variables
  const [worksheets, setWorksheets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // useEffect hook to fetch data when the component mounts
  useEffect(() => {
    const fetchWorksheets = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await axios.get(`${API_URL}/worksheets/`);
        setWorksheets(response.data);
      } catch (err) {
        console.error("Error fetching worksheets:", err);
        setError(err.message || 'Failed to fetch worksheets');
      } finally {
        setLoading(false);
      }
    };

    fetchWorksheets();
  }, []); // Empty dependency array [] means run once on mount

  // Conditional rendering based on state
  if (loading) {
    return <div>Loading worksheets...</div>;
  }

  if (error) {
    return <div style={{ color: 'red' }}>Error: {error}</div>;
  }

  // Render the list if data is loaded successfully
  return (
    <div>
      <h3>Worksheet List:</h3>
      {worksheets.length === 0 ? (
        <p>No worksheets found.</p>
      ) : (
        <ul>
          {/* Map over worksheets and create a Link for each */}
          {worksheets.map((sheet) => (
            <li key={sheet.sheetid}>
              {/* Link to the detail page for this worksheet */}
              <Link to={`/worksheets/${sheet.sheetid}`}>
                ID: {sheet.sheetid} - Name: {sheet.sheetname}
              </Link>
              <span> (Desc: {sheet.sheetdesc || 'N/A'}, Parent: {sheet.parentsheetid})</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default WorksheetList;