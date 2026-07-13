import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';

import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import InteractionsList from './pages/InteractionsList';
import FileImport from './pages/FileImport';
import LogInteractionScreen from './components/LogInteractionScreen';

function App() {
  return (
    <BrowserRouter>
      <Toaster position="top-right" />
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="chat" element={<LogInteractionScreen />} />
          <Route path="interactions" element={<InteractionsList />} />
          <Route path="import" element={<FileImport />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
