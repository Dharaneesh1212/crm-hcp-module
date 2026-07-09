import React from 'react';
import StructuredForm from './StructuredForm';
import ChatInterface from './ChatInterface';

const LogInteractionScreen = () => {
  return (
    <div className="app-container">
      <div className="header">
        <h1>AI-First CRM</h1>
        <p>HCP Interaction Logging Module</p>
      </div>

      <div className="two-panel-layout">
        <StructuredForm />
        <ChatInterface />
      </div>
    </div>
  );
};

export default LogInteractionScreen;
