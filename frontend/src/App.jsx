// frontend/src/App.jsx
import React from 'react';
import { Routes, Route, Link } from 'react-router-dom';
import HomePage from './pages/HomePage';
import WorksheetsPage from './pages/WorksheetsPage';
import WorksheetDetailPage from './pages/WorksheetDetailPage';
import LabelsPage from './pages/LabelsPage';
import TagsPage from './pages/TagsPage';
import ScenariosPage from './pages/ScenariosPage';
import ScenarioDetailPage from './pages/ScenarioDetailPage'; // <-- Import ScenarioDetailPage
import './App.css';

function App() {
  return (
    <div>
      {/* Navigation Links */}
      <nav>
        <ul>
          <li><Link to="/">Home</Link></li>
          <li><Link to="/worksheets">Worksheets</Link></li>
          <li><Link to="/labels">Labels</Link></li>
          <li><Link to="/tags">Tags</Link></li>
          <li><Link to="/scenarios">Scenarios</Link></li>
        </ul>
      </nav>

      <hr />

      {/* Route Definitions */}
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/worksheets" element={<WorksheetsPage />} />
        <Route path="/worksheets/:sheetId" element={<WorksheetDetailPage />} />
        <Route path="/labels" element={<LabelsPage />} />
        <Route path="/tags" element={<TagsPage />} />
        <Route path="/scenarios" element={<ScenariosPage />} />
        {/* --- Add Scenario Detail route --- */}
        <Route path="/scenarios/:scenarioId" element={<ScenarioDetailPage />} />
        {/* --------------------------------- */}
      </Routes>
    </div>
  );
}

export default App;