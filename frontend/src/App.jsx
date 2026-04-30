import React from 'react';
import { Provider } from 'react-redux';
import { store } from './store';
import SplitLayout from './components/SplitLayout';
import InteractionForm from './components/FormPanel/InteractionForm';
import ChatPanel from './components/ChatPanel/ChatPanel';
import './index.css';

function App() {
  return (
    <Provider store={store}>
      <SplitLayout 
        left={<InteractionForm />} 
        right={<ChatPanel />} 
      />
    </Provider>
  );
}

export default App;
