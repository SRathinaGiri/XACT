// frontend/src/pages/TagsPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import TagList from '../components/TagList'; // Import list component
import TagForm from '../components/TagForm'; // Import form component

const API_URL = 'http://127.0.0.1:8000';

function TagsPage() {
  const [tags, setTags] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);

  // Function to fetch tags
  const fetchTags = useCallback(async () => {
    setError(null);
    console.log("Fetching tags...");
    try {
      const response = await axios.get(`${API_URL}/tags/`, { params: { limit: 1000 } });
      setTags(response.data || []);
      console.log("Tags fetched.");
    } catch (err) {
      console.error("Error fetching tags:", err);
      setError(err.message || 'Failed to fetch tags');
      setTags([]);
    } finally {
        setLoading(false); // Always set loading false after attempt
    }
  }, []); // Empty dependency array

  // Initial fetch
  useEffect(() => {
    setLoading(true);
    fetchTags();
  }, [fetchTags]);

  // Handler for successful form submission
  const handleAddSuccess = useCallback(() => {
    setShowAddForm(false);
    fetchTags(); // Refresh the list
  }, [fetchTags]);

  return (
    <div>
      <h2>Tags</h2>

      {error && <div style={{ color: 'red', marginBottom: '10px' }}>Error: {error}</div>}

      {!showAddForm && (
        <button onClick={() => setShowAddForm(true)} style={{ marginBottom: '15px' }} disabled={loading}>
          Add New Tag
        </button>
      )}

      {showAddForm && (
        <TagForm
          onSubmitSuccess={handleAddSuccess}
          onCancel={() => setShowAddForm(false)}
        />
      )}

      {/* Display the list */}
      {(loading && tags.length === 0) ? (
        <div>Loading tags...</div>
      ) : (
        <TagList tags={tags} />
      )}
       {loading && tags.length > 0 && <div style={{marginTop: '10px', fontStyle: 'italic'}}>Refreshing...</div>}

    </div>
  );
}

export default TagsPage;