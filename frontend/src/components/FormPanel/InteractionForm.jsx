import React, { useEffect, useState, useRef } from 'react';
import { useSelector } from 'react-redux';
import StatusBadge from './StatusBadge';

const InteractionForm = () => {
  const form = useSelector((state) => state.interaction);
  const [highlights, setHighlights] = useState({});
  const prevFormRef = useRef(form);

  useEffect(() => {
    const newHighlights = {};
    Object.keys(form).forEach(key => {
      if (form[key] !== prevFormRef.current[key]) {
        newHighlights[key] = true;
      }
    });
    
    if (Object.keys(newHighlights).length > 0) {
      setHighlights(newHighlights);
      const timer = setTimeout(() => setHighlights({}), 1500);
      return () => clearTimeout(timer);
    }
    prevFormRef.current = form;
  }, [form]);

  const materialsOptions = ['Brochure', 'Clinical Data', 'Product Sample', 'Leave-Behind'];

  const getSentimentStyle = (sentiment) => {
    switch(sentiment) {
      case 'Positive': return { background: 'var(--sentiment-pos-bg)', color: 'var(--sentiment-pos-text)', borderColor: 'var(--sentiment-pos-border)' };
      case 'Neutral': return { background: 'var(--sentiment-neu-bg)', color: 'var(--sentiment-neu-text)', borderColor: 'var(--sentiment-neu-border)' };
      case 'Negative': return { background: 'var(--sentiment-neg-bg)', color: 'var(--sentiment-neg-text)', borderColor: 'var(--sentiment-neg-border)' };
      default: return {};
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div className="panel-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span>Interaction Details</span>
        <StatusBadge status={form.status} />
      </div>
      
      <div style={{ padding: '24px', overflowY: 'auto', flex: 1 }}>
        <div className="input-container">
          <label className="form-label">HCP Name</label>
          <input 
            type="text" 
            className={`read-only-input ${highlights.hcpName ? 'highlight-update' : ''}`}
            value={form.hcpName}
            disabled
            readOnly
          />
        </div>

        <div className="input-container">
          <label className="form-label">Date</label>
          <input 
            type="date" 
            className={`read-only-input ${highlights.date ? 'highlight-update' : ''}`}
            value={form.date}
            disabled
            readOnly
          />
        </div>

        <div className="input-container">
          <label className="form-label">Product Discussed</label>
          <input 
            type="text" 
            className={`read-only-input ${highlights.productDiscussed ? 'highlight-update' : ''}`}
            value={form.productDiscussed}
            disabled
            readOnly
          />
        </div>

        <div className="input-container">
          <label className="form-label">Sentiment</label>
          <div 
            className={`read-only-input ${highlights.sentiment ? 'highlight-update' : ''}`}
            style={{ ...getSentimentStyle(form.sentiment), fontWeight: 600 }}
          >
            {form.sentiment || 'N/A'}
          </div>
        </div>

        <div className="input-container">
          <label className="form-label">Interaction Type</label>
          <div className={`read-only-input ${highlights.interactionType ? 'highlight-update' : ''}`}>
            {form.interactionType || 'N/A'}
          </div>
        </div>

        <div className="input-container">
          <label className="form-label">Materials Shared</label>
          <div className="pill-container">
            {materialsOptions.map(option => (
              <div 
                key={option} 
                className={`pill ${form.materialsShared?.includes(option) ? 'active' : ''}`}
              >
                {option}
              </div>
            ))}
          </div>
        </div>

        <div className="input-container">
          <label className="form-label">Notes/Summary</label>
          <textarea 
            className={`read-only-input ${highlights.notes ? 'highlight-update' : ''}`}
            value={form.notes}
            style={{ height: '120px', resize: 'none' }}
            disabled
            readOnly
          />
        </div>
      </div>
    </div>
  );
};

export default InteractionForm;
