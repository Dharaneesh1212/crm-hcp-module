import React, { useState, useEffect, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { updateFormField, logStructuredInteraction, clearForm } from '../store/interactionSlice';
import { FileText, Save, RefreshCw, User, Calendar, Clock, Pill, ClipboardList, Activity } from 'lucide-react';

const StructuredForm = () => {
  const dispatch = useDispatch();
  const formState = useSelector((state) => state.interactions.formState);
  const prevFormState = useRef(formState);
  const [loading, setLoading] = useState(false);
  
  // Track which fields were recently updated by AI
  const [updatedFields, setUpdatedFields] = useState({});

  useEffect(() => {
    const newUpdates = {};
    Object.keys(formState).forEach(key => {
      // If AI changed the value and it's not empty, highlight it
      if (formState[key] !== prevFormState.current[key] && formState[key] !== '') {
        newUpdates[key] = true;
      }
    });

    if (Object.keys(newUpdates).length > 0) {
      setUpdatedFields(newUpdates);
      const timer = setTimeout(() => {
        setUpdatedFields({});
      }, 2000);
      return () => clearTimeout(timer);
    }
    prevFormState.current = formState;
  }, [formState]);

  const handleChange = (field, value) => {
    dispatch(updateFormField({ field, value }));
  };

  const handleSave = async () => {
    setLoading(true);
    await dispatch(logStructuredInteraction(formState));
    dispatch(clearForm());
    setLoading(false);
  };

  const handleClear = () => {
    dispatch(clearForm());
  };

  const getFieldClass = (fieldName) => {
    return `form-control ${updatedFields[fieldName] ? 'highlight-update' : ''}`;
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <FileText size={24} color="var(--primary)" /> 
        Log Interaction
      </div>
      
      <div className="form-scroll-area">
        <div className="form-group">
          <label><User size={16} color="var(--text-light)"/> HCP Name</label>
          <input
            type="text"
            className={getFieldClass('hcp_name')}
            placeholder="e.g. Dr. John Doe"
            value={formState.hcp_name || ''}
            onChange={(e) => handleChange('hcp_name', e.target.value)}
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label><ClipboardList size={16} color="var(--text-light)"/> Interaction Type</label>
            <select 
              className={getFieldClass('interaction_type')}
              value={formState.interaction_type || ''}
              onChange={(e) => handleChange('interaction_type', e.target.value)}
            >
              <option value="">Select type...</option>
              <option value="Visit">Visit</option>
              <option value="In-person">In-person</option>
              <option value="Virtual">Virtual</option>
              <option value="Email">Email</option>
              <option value="Phone">Phone</option>
            </select>
          </div>

          <div className="form-group">
            <label><Activity size={16} color="var(--text-light)"/> Status</label>
            <select 
              className={`${getFieldClass('interaction_status')} status-${(formState.interaction_status || '').toLowerCase()}`}
              value={formState.interaction_status || ''}
              onChange={(e) => handleChange('interaction_status', e.target.value)}
            >
              <option value="">Select status...</option>
              <option value="Confirmed">Confirmed</option>
              <option value="Hold">Hold</option>
              <option value="Rejected">Rejected</option>
            </select>
          </div>
        </div>

        {(formState.interaction_status === 'Hold' || formState.interaction_status === 'Rejected') && (
          <div className="form-group">
            <label><FileText size={16} color="var(--text-light)"/> Reason</label>
            <textarea
              className={getFieldClass('reason')}
              placeholder={`Reason for ${formState.interaction_status} status...`}
              value={formState.reason || ''}
              onChange={(e) => handleChange('reason', e.target.value)}
            ></textarea>
          </div>
        )}
        
        <div className="form-row">
          <div className="form-group">
            <label><Calendar size={16} color="var(--text-light)"/> Date</label>
            <input
              type="date"
              className={getFieldClass('date')}
              value={formState.date || ''}
              onChange={(e) => handleChange('date', e.target.value)}
            />
          </div>
          
          <div className="form-group">
            <label><Clock size={16} color="var(--text-light)"/> Time</label>
            <input
              type="time"
              className={getFieldClass('time')}
              value={formState.time || ''}
              onChange={(e) => handleChange('time', e.target.value)}
            />
          </div>
        </div>

        <div className="form-group">
          <label><Pill size={16} color="var(--text-light)"/> Product Discussed</label>
          <input
            type="text"
            className={getFieldClass('product_discussed')}
            placeholder="e.g. CardioMed 200mg"
            value={formState.product_discussed || ''}
            onChange={(e) => handleChange('product_discussed', e.target.value)}
          />
        </div>

        <div className="form-group">
          <label><FileText size={16} color="var(--text-light)"/> Discussion Notes</label>
          <textarea
            className={getFieldClass('discussion_notes')}
            placeholder="Detailed notes about the visit, topics discussed, medications, next steps..."
            value={formState.discussion_notes || ''}
            onChange={(e) => handleChange('discussion_notes', e.target.value)}
          ></textarea>
        </div>

        <div className="form-group">
          <label><Calendar size={16} color="var(--text-light)"/> Follow-up</label>
          <input
            type="text"
            className={getFieldClass('follow_up')}
            placeholder="e.g. Next Tuesday"
            value={formState.follow_up || ''}
            onChange={(e) => handleChange('follow_up', e.target.value)}
          />
        </div>
      </div>

      <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid var(--border)' }}>
        <button 
          className="btn btn-secondary" 
          style={{ flex: 1 }}
          onClick={handleClear}
          disabled={loading}
        >
          <RefreshCw size={18} /> Clear
        </button>
        <button 
          className="btn btn-primary" 
          style={{ flex: 2 }}
          onClick={handleSave}
          disabled={loading}
        >
          <Save size={18} /> {loading ? 'Saving...' : 'Save Interaction'}
        </button>
      </div>
    </div>
  );
};

export default StructuredForm;
