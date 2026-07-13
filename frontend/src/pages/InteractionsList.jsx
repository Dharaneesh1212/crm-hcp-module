import React, { useState, useEffect } from 'react';
import { Search, Filter, Eye, Edit2, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';

const InteractionsList = () => {
  const [interactions, setInteractions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [expandedId, setExpandedId] = useState(null);
  const [editId, setEditId] = useState(null);
  const [editFormData, setEditFormData] = useState({});

  const fetchInteractions = async () => {
    setLoading(true);
    try {
      const query = new URLSearchParams({ page, limit: 10 });
      if (search) query.append('search', search);
      if (statusFilter) query.append('status', statusFilter);

      const res = await fetch(`http://localhost:8000/api/interactions?${query.toString()}`);
      const data = await res.json();
      setInteractions(data.data);
      setTotal(data.total);
    } catch (err) {
      toast.error('Failed to load interactions');
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchInteractions();
  }, [page, search, statusFilter]);

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this interaction?')) return;
    try {
      const res = await fetch(`http://localhost:8000/api/interactions/${id}`, { method: 'DELETE' });
      if (res.ok) {
        toast.success('Interaction deleted');
        fetchInteractions();
      } else {
        toast.error('Failed to delete');
      }
    } catch (err) {
      toast.error('Error deleting interaction');
    }
  };

  const handleEditClick = (int) => {
    setEditId(int.id);
    setEditFormData(int);
    setExpandedId(null);
  };

  const handleEditSave = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/interactions/${editId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editFormData)
      });
      if (res.ok) {
        toast.success('Interaction updated');
        setEditId(null);
        fetchInteractions();
      } else {
        toast.error('Failed to update');
      }
    } catch (err) {
      toast.error('Error updating interaction');
    }
  };

  return (
    <div className="interactions-page">
      <header className="page-header flex-between">
        <div>
          <h1>Interactions</h1>
          <p>Manage and view all HCP interactions.</p>
        </div>
      </header>

      <div className="table-controls">
        <div className="search-box">
          <Search size={18} className="search-icon" />
          <input 
            type="text" 
            placeholder="Search by HCP or product..." 
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="form-control"
          />
        </div>
        <select 
          className="form-control filter-select"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="Confirmed">Confirmed</option>
          <option value="Hold">Hold</option>
          <option value="Rejected">Rejected</option>
        </select>
      </div>

      <div className="table-container">
        {loading ? (
          <div className="loading-state">Loading records...</div>
        ) : interactions.length === 0 ? (
          <div className="empty-state">No interactions found.</div>
        ) : (
          <table className="data-table">
            <thead>
              <tr>
                <th>HCP Name</th>
                <th>Date & Time</th>
                <th>Type</th>
                <th>Product</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {interactions.map(int => (
                <React.Fragment key={int.id}>
                  <tr>
                    <td className="fw-600">{int.hcp_name || 'Unknown'}</td>
                    <td>{int.date} {int.time}</td>
                    <td>{int.interaction_type}</td>
                    <td>{int.product_discussed}</td>
                    <td>
                      <span className={`badge status-${int.interaction_status?.toLowerCase() || 'default'}`}>
                        {int.interaction_status || 'Pending'}
                      </span>
                    </td>
                    <td className="actions-cell">
                      <button className="icon-btn" title="View Timeline" onClick={() => { setExpandedId(expandedId === int.id ? null : int.id); setEditId(null); }}>
                        <Eye size={18} />
                      </button>
                      <button className="icon-btn" title="Edit" onClick={() => handleEditClick(int)}><Edit2 size={18} /></button>
                      <button className="icon-btn text-danger" title="Delete" onClick={() => handleDelete(int.id)}>
                        <Trash2 size={18} />
                      </button>
                    </td>
                  </tr>
                  {editId === int.id && (
                    <tr className="expanded-row">
                      <td colSpan="6">
                        <div className="p-1rem">
                          <h4>Edit Interaction</h4>
                          <div className="form-row mt-1rem">
                            <div className="form-group">
                              <label>HCP Name</label>
                              <input className="form-control" value={editFormData.hcp_name || ''} onChange={e => setEditFormData({...editFormData, hcp_name: e.target.value})} />
                            </div>
                            <div className="form-group">
                              <label>Status</label>
                              <select className="form-control" value={editFormData.interaction_status || ''} onChange={e => setEditFormData({...editFormData, interaction_status: e.target.value})}>
                                <option value="Confirmed">Confirmed</option>
                                <option value="Hold">Hold</option>
                                <option value="Rejected">Rejected</option>
                              </select>
                            </div>
                          </div>
                          <div className="form-group mt-1rem">
                            <label>Discussion Notes</label>
                            <textarea className="form-control" value={editFormData.discussion_notes || ''} onChange={e => setEditFormData({...editFormData, discussion_notes: e.target.value})}></textarea>
                          </div>
                          <div className="mt-1rem flex gap-1rem">
                            <button className="btn btn-primary" onClick={handleEditSave}>Save Changes</button>
                            <button className="btn btn-secondary" onClick={() => setEditId(null)}>Cancel</button>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                  {expandedId === int.id && editId !== int.id && (
                    <tr className="expanded-row">
                      <td colSpan="6">
                        <div className="expanded-details">
                          <div className="details-section">
                            <h4>Interaction Details</h4>
                            <div className="detail-item">
                              <span className="fw-600">Discussion Notes:</span>
                              <p className="mt-1">{int.discussion_notes || 'No notes available.'}</p>
                            </div>
                            {int.reason && (
                              <div className="detail-item mt-1rem">
                                <span className="fw-600">Reason:</span>
                                <p className="mt-1">{int.reason}</p>
                              </div>
                            )}
                            {int.key_discussion_points && Array.isArray(int.key_discussion_points) && int.key_discussion_points.length > 0 && (
                              <div className="detail-item mt-1rem">
                                <span className="fw-600">Key Discussion Points:</span>
                                <ul className="ml-2rem mt-1">
                                  {int.key_discussion_points.map((pt, i) => <li key={i}>{pt}</li>)}
                                </ul>
                              </div>
                            )}
                            {int.next_recommended_action && (
                              <div className="detail-item mt-1rem">
                                <span className="fw-600">Next Recommended Action:</span>
                                <p className="mt-1 text-primary fw-600">{int.next_recommended_action}</p>
                              </div>
                            )}
                          </div>
                          <div className="timeline-container" style={{ margin: 0 }}>
                            <h4>Interaction Lifecycle Timeline</h4>
                            <div className="timeline">
                              <div className="timeline-item completed">
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">Conversation Captured</div>
                              </div>
                              <div className="timeline-item completed">
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">AI Extraction & Validation</div>
                              </div>
                              <div className="timeline-item completed">
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">
                                  CRM Summary Generated
                                  <p className="text-muted text-sm mt-1">{int.crm_summary}</p>
                                </div>
                              </div>
                              <div className="timeline-item completed">
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">Interaction Saved</div>
                              </div>
                              <div className={`timeline-item ${int.follow_up_suggestion ? 'pending' : 'completed'}`}>
                                <div className="timeline-marker"></div>
                                <div className="timeline-content">
                                  {int.follow_up_suggestion ? `Follow-up: ${int.follow_up_suggestion}` : 'No Follow-up Required'}
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              ))}
            </tbody>
          </table>
        )}
      </div>
      
      <div className="pagination">
        <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="btn btn-secondary">Previous</button>
        <span>Page {page}</span>
        <button disabled={page * 10 >= total} onClick={() => setPage(p => p + 1)} className="btn btn-secondary">Next</button>
      </div>
    </div>
  );
};

export default InteractionsList;
