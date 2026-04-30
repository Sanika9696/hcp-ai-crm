import React from 'react';

const SplitLayout = ({ left, right }) => {
  return (
    <div style={{ display: 'flex', height: '100vh', width: '100vw', overflow: 'hidden' }}>
      <div style={{ 
        width: '40%', 
        height: '100%', 
        borderRight: '1px solid var(--border-light)',
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panel-white)'
      }}>
        {left}
      </div>
      <div style={{ 
        width: '60%', 
        height: '100%', 
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: '#F8FAFC'
      }}>
        {right}
      </div>
    </div>
  );
};

export default SplitLayout;
