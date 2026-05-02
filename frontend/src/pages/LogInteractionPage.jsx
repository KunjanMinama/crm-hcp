import React, { useState } from 'react';
import LogInteractionForm from '../components/LogInteractionForm';
import AIChatPanel from '../components/AIChatPanel';

export default function LogInteractionPage() {
  const [activeTab, setActiveTab] = useState('form');

  return (
    <div style={styles.pageWrapper}>
      {/* Top Nav */}
      <div style={styles.topNav}>
        <div style={styles.navBrand}>
          <span style={styles.navIcon}>💊</span>
          <span style={styles.navTitle}>CRM HCP Module</span>
        </div>
        <div style={styles.navUser}>
          <span style={styles.navUserAvatar}>👤</span>
          <span style={styles.navUserName}>Field Rep</span>
        </div>
      </div>

      {/* Page Title */}
      <div style={styles.pageTitleBar}>
        <h1 style={styles.pageTitle}>Log HCP Interaction</h1>
        <p style={styles.pageSubtitle}>
          Use the form or chat with the AI assistant to log your interaction
        </p>
      </div>

      {/* Mobile Tabs (visible on small screens) */}
      <div style={styles.mobileTabs}>
        <button
          style={activeTab === 'form' ? styles.tabActive : styles.tab}
          onClick={() => setActiveTab('form')}
        >
          📋 Form
        </button>
        <button
          style={activeTab === 'chat' ? styles.tabActive : styles.tab}
          onClick={() => setActiveTab('chat')}
        >
          🤖 AI Assistant
        </button>
      </div>

      {/* Main Content */}
      <div style={styles.mainContent}>
        {/* Left Panel - Form */}
        <div
          style={{
            ...styles.leftPanel,
            display:
              activeTab === 'form' || window.innerWidth > 768 ? 'flex' : 'none',
          }}
        >
          <LogInteractionForm />
        </div>

        {/* Divider */}
        <div style={styles.divider} />

        {/* Right Panel - AI Chat */}
        <div
          style={{
            ...styles.rightPanel,
            display:
              activeTab === 'chat' || window.innerWidth > 768 ? 'flex' : 'none',
          }}
        >
          <AIChatPanel />
        </div>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────
// Styles
// ─────────────────────────────────────────
const styles = {
  pageWrapper: {
    minHeight: '100vh',
    backgroundColor: '#f3f4f6',
    fontFamily: "'Inter', sans-serif",
    display: 'flex',
    flexDirection: 'column',
  },

  // Top Nav
  topNav: {
    backgroundColor: '#1e3a5f',
    padding: '14px 28px',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  navBrand: {
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
  },
  navIcon: {
    fontSize: '22px',
  },
  navTitle: {
    color: '#ffffff',
    fontSize: '16px',
    fontWeight: '700',
    letterSpacing: '0.02em',
  },
  navUser: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    color: '#cbd5e1',
    fontSize: '14px',
  },
  navUserAvatar: {
    fontSize: '18px',
  },
  navUserName: {
    color: '#e2e8f0',
    fontSize: '13px',
  },

  // Page Title Bar
  pageTitleBar: {
    padding: '20px 28px 12px',
    backgroundColor: '#f3f4f6',
  },
  pageTitle: {
    fontSize: '20px',
    fontWeight: '700',
    color: '#111827',
    margin: '0 0 4px 0',
  },
  pageSubtitle: {
    fontSize: '13px',
    color: '#6b7280',
    margin: 0,
  },

  // Mobile Tabs
  mobileTabs: {
    display: 'flex',
    gap: '8px',
    padding: '0 28px 12px',
    backgroundColor: '#f3f4f6',
  },
  tab: {
    padding: '8px 20px',
    border: '1px solid #d1d5db',
    borderRadius: '8px',
    backgroundColor: '#ffffff',
    cursor: 'pointer',
    fontSize: '13px',
    fontWeight: '500',
    color: '#6b7280',
    fontFamily: "'Inter', sans-serif",
  },
  tabActive: {
    padding: '8px 20px',
    border: '1px solid #2563eb',
    borderRadius: '8px',
    backgroundColor: '#eff6ff',
    cursor: 'pointer',
    fontSize: '13px',
    fontWeight: '600',
    color: '#2563eb',
    fontFamily: "'Inter', sans-serif",
  },
  // Main Content
  mainContent: {
    display: 'flex',
    flex: 1,
    gap: '0',
    padding: '0 28px 28px',
    height: 'calc(100vh - 160px)',
  },
  leftPanel: {
    flex: 1,
    backgroundColor: '#ffffff',
    borderRadius: '12px 0 0 12px',
    boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
    overflowY: 'auto',
    display: 'flex',
    flexDirection: 'column',
  },
  divider: {
    width: '1px',
    backgroundColor: '#e5e7eb',
  },
  rightPanel: {
    flex: 1,
    backgroundColor: '#ffffff',
    borderRadius: '0 12px 12px 0',
    boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
  },
};