import React, { useState } from 'react';
import { Sparkles, BookOpen } from 'lucide-react';
import { KnowledgeDocument } from '../services/api';

interface KnowledgeDocsViewProps {
  documents: KnowledgeDocument[];
}

export const KnowledgeDocsView: React.FC<KnowledgeDocsViewProps> = ({ documents }) => {
  const [selectedIndex, setSelectedIndex] = useState<number>(0);

  if (documents.length === 0) {
    return (
      <div className="glass-card" style={{ padding: '36px', textAlign: 'center' }}>
        <BookOpen size={36} color="var(--text-muted)" style={{ margin: '0 auto 12px' }} />
        <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>Sin documentación generada aún</h4>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
          Al ejecutar una auditoría, el Agente Documentador generará automáticamente ADRs y resúmenes de módulos.
        </p>
      </div>
    );
  }

  const activeDoc = documents[selectedIndex] || documents[0];

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: '20px' }}>
      {/* Sidebar Doc List */}
      <div className="glass-card" style={{ padding: '16px', display: 'flex', flexDirection: 'column', gap: '8px', height: 'fit-content' }}>
        <h4 style={{ fontSize: '0.9rem', fontWeight: 700, paddingBottom: '8px', borderBottom: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <Sparkles size={16} color="var(--accent-indigo)" />
          Documentos Vivos ({documents.length})
        </h4>

        {documents.map((doc, idx) => {
          const isSelected = selectedIndex === idx;
          return (
            <button
              key={doc.id || idx}
              onClick={() => setSelectedIndex(idx)}
              style={{
                textAlign: 'left',
                padding: '10px 12px',
                borderRadius: '10px',
                background: isSelected ? 'rgba(99, 102, 241, 0.15)' : 'transparent',
                border: isSelected ? '1px solid rgba(99, 102, 241, 0.4)' : '1px solid transparent',
                color: isSelected ? '#ffffff' : 'var(--text-secondary)',
                cursor: 'pointer',
                transition: 'all 0.2s ease',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '4px' }}>
                <span className={`badge ${doc.tipo === 'adr' ? 'badge-warning' : 'badge-info'}`} style={{ fontSize: '0.65rem' }}>
                  {doc.tipo.toUpperCase()}
                </span>
                <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                  {new Date(doc.created_at).toLocaleDateString()}
                </span>
              </div>
              <p style={{ fontSize: '0.82rem', fontWeight: isSelected ? 600 : 400, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {doc.titulo}
              </p>
            </button>
          );
        })}
      </div>

      {/* Main Document Content */}
      <div className="glass-card" style={{ padding: '28px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
          <div>
            <h3 style={{ fontSize: '1.2rem', fontWeight: 800 }}>{activeDoc.titulo}</h3>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>{activeDoc.path}</span>
          </div>
          <span className="badge badge-success">Autogenerado por IA</span>
        </div>

        <div style={{ lineHeight: 1.7, fontSize: '0.9rem', color: '#e2e8f0', whiteSpace: 'pre-wrap', fontFamily: 'var(--font-mono)' }}>
          {activeDoc.contenido}
        </div>
      </div>
    </div>
  );
};
