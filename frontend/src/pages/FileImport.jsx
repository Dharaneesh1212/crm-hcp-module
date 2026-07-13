import React, { useState, useCallback } from 'react';
import { UploadCloud, File, AlertCircle, Check } from 'lucide-react';
import toast from 'react-hot-toast';

const FileImport = () => {
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [previewData, setPreviewData] = useState([]);

  const onDragOver = (e) => { e.preventDefault(); setIsDragging(true); };
  const onDragLeave = () => setIsDragging(false);
  const onDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const handleProcessFile = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);
    
    try {
      const res = await fetch('http://localhost:8000/api/import', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.data) {
        setPreviewData(data.data);
        toast.success(`Extracted ${data.data.length} interactions.`);
      }
    } catch (err) {
      toast.error('Failed to process file');
    }
    setLoading(false);
  };

  const handleBulkSave = async () => {
    setLoading(true);
    let successCount = 0;
    for (const item of previewData) {
      try {
        const res = await fetch('http://localhost:8000/api/interactions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(item)
        });
        if (res.ok) {
          successCount++;
        } else {
          const errorData = await res.json();
          console.error("Save error:", errorData);
        }
      } catch (err) {
        console.error(err);
      }
    }
    setLoading(false);
    toast.success(`Successfully saved ${successCount} interactions.`);
    setPreviewData([]);
    setFile(null);
  };

  return (
    <div className="file-import-page">
      <header className="page-header">
        <h1>AI File Import</h1>
        <p>Upload Excel, CSV, or Word documents and let AI extract HCP interactions.</p>
      </header>

      {!previewData.length ? (
        <div 
          className={`dropzone ${isDragging ? 'dragging' : ''}`}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
        >
          <UploadCloud size={48} className="dropzone-icon" />
          <h3>{file ? file.name : 'Drag & Drop your file here'}</h3>
          <p>Supports .xlsx, .csv, .docx</p>
          <input 
            type="file" 
            id="fileInput" 
            className="hidden" 
            onChange={(e) => setFile(e.target.files[0])}
            accept=".csv, .xlsx, .docx"
          />
          <button className="btn btn-secondary mt-1rem" onClick={() => document.getElementById('fileInput').click()}>
            Browse Files
          </button>

          {file && (
            <button className="btn btn-primary mt-1rem" onClick={handleProcessFile} disabled={loading}>
              {loading ? 'Processing with AI...' : 'Extract Interactions'}
            </button>
          )}
        </div>
      ) : (
        <div className="preview-section">
          <div className="flex-between mb-1rem">
            <h3>Extracted Preview ({previewData.length})</h3>
            <button className="btn btn-primary" onClick={handleBulkSave} disabled={loading}>
              {loading ? 'Saving...' : 'Confirm & Save All'}
            </button>
          </div>
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>HCP Name</th>
                  <th>Date</th>
                  <th>Status</th>
                  <th>Valid</th>
                </tr>
              </thead>
              <tbody>
                {previewData.map((item, idx) => {
                  const isValid = item.hcp_name && item.date && item.interaction_status;
                  return (
                    <tr key={idx}>
                      <td>{item.hcp_name || <span className="text-danger">Missing</span>}</td>
                      <td>{item.date || '—'}</td>
                      <td>{item.interaction_status || '—'}</td>
                      <td>
                        {isValid ? <Check className="text-success" size={20}/> : <AlertCircle className="text-danger" size={20}/>}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default FileImport;
