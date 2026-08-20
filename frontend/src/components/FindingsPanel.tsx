import React, { useState } from 'react';
import { CheckCircle2, BookOpen, Wrench, FileCode2 } from 'lucide-react';
import { FindingItem } from '../services/api';

interface FindingsPanelProps {
  findings: FindingItem[];
}

export const FindingsPanel: React.FC<FindingsPanelProps> = ({ findings }) => {
  const [selectedSeverity, setSelectedSeverity] = useState<string>('ALL');

  const filteredFindings = findings.filter((f) => {
    if (selectedSeverity === 'ALL') return true;
    return f.severidad.toUpperCase() === selectedSeverity;
  });

  const criticalCount = findings.filter((f) => f.severidad === 'critical').length;
  const highCount = findings.filter((f) => f.severidad === 'high').length;
  const warnCount = findings.filter((f) => f.severidad === 'warning').length;

  return (
    <div>
      {/* Filters Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px', marginBottom: '20px' }}>
        <div>
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700 }}>Hallazgos y Violaciones de Calidad</h3>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
            Juicios estructurados generados por el LLM contrastados contra la base de conocimiento
          </p>
        </div>

        {/* Severity Filter Pills */}
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', overflowX: 'auto', paddingBottom: '4px' }}>
          <button
            onClick={() => setSelectedSeverity('ALL')}
            className={`btn-secondary ${selectedSeverity === 'ALL' ? 'tab-button active' : ''}`}
            style={{ padding: '6px 12px', fontSize: '0.8rem', flexShrink: 0 }}
          >
            Todos ({findings.length})
          </button>
          <button
            onClick={() => setSelectedSeverity('CRITICAL')}
            className={`btn-secondary ${selectedSeverity === 'CRITICAL' ? 'tab-button active' : ''}`}
            style={{ padding: '6px 12px', fontSize: '0.8rem', color: criticalCount > 0 ? 'var(--accent-rose)' : 'inherit', flexShrink: 0 }}
          >
            Críticos ({criticalCount})
          </button>
          <button
            onClick={() => setSelectedSeverity('HIGH')}
            className={`btn-secondary ${selectedSeverity === 'HIGH' ? 'tab-button active' : ''}`}
            style={{ padding: '6px 12px', fontSize: '0.8rem', color: highCount > 0 ? '#fb7185' : 'inherit', flexShrink: 0 }}
          >
            Altos ({highCount})
          </button>
          <button
            onClick={() => setSelectedSeverity('WARNING')}
            className={`btn-secondary ${selectedSeverity === 'WARNING' ? 'tab-button active' : ''}`}
            style={{ padding: '6px 12px', fontSize: '0.8rem', color: warnCount > 0 ? 'var(--accent-amber)' : 'inherit', flexShrink: 0 }}
          >
            Advertencias ({warnCount})
          </button>
        </div>
      </div>

      {/* Findings List */}
      {filteredFindings.length === 0 ? (
        <div className="glass-card" style={{ padding: '40px', textAlign: 'center' }}>
          <CheckCircle2 size={40} color="var(--accent-emerald)" style={{ margin: '0 auto 12px' }} />
          <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>¡Excelente! No hay violaciones detectadas</h4>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>El código analizado cumple con los criterios de calidad evaluados.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {filteredFindings.map((f, idx) => (
            <div key={f.id || idx} className="glass-card" style={{ padding: '20px' }}>
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '12px', marginBottom: '10px', flexWrap: 'wrap' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                  <span className={`badge badge-${f.severidad}`}>
                    {f.severidad}
                  </span>
                  <span className="badge badge-info">
                    {f.criterio.replace('_', ' ')}
                  </span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.85rem', color: 'var(--text-primary)', fontFamily: 'var(--font-mono)', wordBreak: 'break-all' }}>
                    <FileCode2 size={16} color="var(--accent-indigo)" style={{ flexShrink: 0 }} />
                    <strong>{f.file_path}</strong>
                    {f.line_number && <span style={{ color: 'var(--text-muted)' }}>:L{f.line_number}</span>}
                    {f.function_name && <span style={{ color: 'var(--accent-cyan)' }}>({f.function_name})</span>}
                  </div>
                </div>

                {f.rag_source && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.75rem', color: 'var(--accent-indigo)', background: 'rgba(99, 102, 241, 0.1)', padding: '4px 10px', borderRadius: '8px', flexShrink: 0 }}>
                    <BookOpen size={12} />
                    <span>Fuente: {f.rag_source}</span>
                  </div>
                )}
              </div>

              {/* Explanation */}
              <p style={{ fontSize: '0.88rem', color: 'var(--text-primary)', marginBottom: '12px', lineHeight: 1.6 }}>
                {f.explicacion}
              </p>

              {/* Refactoring Suggestion */}
              {f.sugerencia && (
                <div style={{ background: 'rgba(16, 185, 129, 0.06)', borderLeft: '3px solid var(--accent-emerald)', padding: '10px 14px', borderRadius: '0 8px 8px 0', display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
                  <Wrench size={16} color="var(--accent-emerald)" style={{ flexShrink: 0, marginTop: '2px' }} />
                  <div>
                    <span style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--accent-emerald)', textTransform: 'uppercase', display: 'block', marginBottom: '2px' }}>
                      Sugerencia de Refactorización:
                    </span>
                    <p style={{ fontSize: '0.82rem', color: '#e2e8f0' }}>{f.sugerencia}</p>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
