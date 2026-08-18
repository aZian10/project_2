import React from 'react';
import { Shield, Activity } from 'lucide-react';

interface NavbarProps {
  systemStatus: string;
  totalRepos: number;
}

export const Navbar: React.FC<NavbarProps> = ({ systemStatus, totalRepos }) => {
  return (
    <header className="glass-panel" style={{ borderRadius: 0, borderTop: 0, borderLeft: 0, borderRight: 0, padding: '16px 0', position: 'sticky', top: 0, zIndex: 50 }}>
      <div className="container" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        {/* Brand Logo */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ 
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)', 
            width: '40px', 
            height: '40px', 
            borderRadius: '12px', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            boxShadow: '0 0 20px rgba(99, 102, 241, 0.4)'
          }}>
            <Shield size={22} color="#ffffff" />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h1 style={{ fontSize: '1.25rem', fontWeight: 800, letterSpacing: '-0.02em' }}>
                Code<span className="gradient-text">Sentinel</span>
              </h1>
              <span className="badge badge-info" style={{ fontSize: '0.65rem', padding: '2px 8px' }}>v1.0 AI-RAG</span>
            </div>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Continuous Multi-Language Code Review & Live ADRs</p>
          </div>
        </div>

        {/* Status Indicators */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(255, 255, 255, 0.04)', padding: '6px 14px', borderRadius: '9999px', border: '1px solid var(--border-color)', fontSize: '0.8rem' }}>
            <span style={{ 
              width: '8px', 
              height: '8px', 
              borderRadius: '50%', 
              backgroundColor: systemStatus === 'healthy' ? 'var(--accent-emerald)' : 'var(--accent-amber)',
              boxShadow: systemStatus === 'healthy' ? '0 0 10px var(--accent-emerald)' : 'none'
            }} className="animate-pulse-slow" />
            <span style={{ color: 'var(--text-secondary)' }}>RAG & LLM Engine:</span>
            <span style={{ fontWeight: 600, color: systemStatus === 'healthy' ? 'var(--accent-emerald)' : 'var(--accent-amber)' }}>
              {systemStatus === 'healthy' ? 'ONLINE' : 'CONNECTING'}
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(255, 255, 255, 0.04)', padding: '6px 14px', borderRadius: '9999px', border: '1px solid var(--border-color)', fontSize: '0.8rem' }}>
            <Activity size={14} color="var(--accent-indigo)" />
            <span style={{ color: 'var(--text-secondary)' }}>Repos vigilados:</span>
            <span style={{ fontWeight: 700, color: 'var(--text-primary)' }}>{totalRepos}</span>
          </div>
        </div>
      </div>
    </header>
  );
};
