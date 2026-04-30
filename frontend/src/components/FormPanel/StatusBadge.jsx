import React from 'react';

const StatusBadge = ({ status }) => {
  const getStatusClass = () => {
    switch (status?.toLowerCase()) {
      case 'logged': return 'status-logged';
      case 'updated': return 'status-updated';
      default: return 'status-draft';
    }
  };

  return (
    <span className={`status-badge ${getStatusClass()}`}>
      {status || 'Draft'}
    </span>
  );
};

export default StatusBadge;
