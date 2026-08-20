import React, { useState } from 'react';
import { 
  X, 
  Boxes, 
  CheckCircle2, 
  AlertTriangle, 
  ShieldAlert, 
  ArrowUpCircle, 
  RefreshCw, 
  Copy, 
  Check, 
  Filter
} from 'lucide-react';
import { DependencyAuditResponse, DependencyItem } from '../services/api';

interface DependenciesModalProps {
  isOpen: boolean;
  onClose: () => void;
  data: DependencyAuditResponse | null;
  isLoading?: boolean;
}

export const DependenciesModal: React.FC<DependenciesModalProps> = ({
  isOpen,
  onClose,
  data,
  isLoading = false,
}) => {
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [copiedIndex, setCopiedIndex] = useState<number | null>(null);

  if (!isOpen) return null;

  const dependencies: DependencyItem[] = data?.dependencies || [];

  const filteredDeps = dependencies.filter((dep) => {
    if (filterStatus === 'incompatible') return dep.status === 'incompatible';
    if (filterStatus === 'outdated') return dep.status !== 'up_to_date';
    if (filterStatus === 'up_to_date') return dep.status === 'up_to_date';
    if (filterStatus === 'major') return dep.status === 'major_update';
    return true;
  });

  const handleCopyCommand = (command: string, index: number) => {
    if (!command) return;
    navigator.clipboard.writeText(command);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'incompatible':
        return (
          <span style={{ 
            display: 'inline-flex', 
            alignItems: 'center', 
            gap: '4px', 
            background: 'rgba(244, 63, 94, 0.15)', 
            color: '#f43f5e', 
            border: '1px solid rgba(244, 63, 94, 0.3)', 
            padding: '3px 8px', 
            borderRadius: '6px', 
            fontSize: '0.72rem', 
            fontWeight: 700 
          }}>
            <ShieldAlert size={12} /> Incompatible
          </span>
        );
      case 'major_update':
        return (
          <span style={{ 
            display: 'inline-flex', 
            alignItems: 'center', 
            gap: '4px', 
            background: 'rgba(225, 29, 72, 0.12)', 
            color: '#fb7185', 
            border: '1px solid rgba(225, 29, 72, 0.25)', 
            padding: '3px 8px', 
            borderRadius: '6px', 
            fontSize: '0.72rem', 
            fontWeight: 600 
          }}>
            <AlertTriangle size={12} /> Major Update
          </span>
        );
      case 'minor_update':
        return (
          <span style={{ 
            display: 'inline-flex', 
            alignItems: 'center', 
            gap: '4px', 
            background: 'rgba(245, 158, 11, 0.15)', 
            color: '#f59e0b', 
            border: '1px solid rgba(245, 158, 11, 0.3)', 
            padding: '3px 8px', 
            borderRadius: '6px', 
            fontSize: '0.72rem', 
            fontWeight: 600 
          }}>
            <ArrowUpCircle size={12} /> Minor Update
          </span>
        );
      case 'patch_update':
        return (
          <span style={{ 
            display: 'inline-flex', 
            alignItems: 'center', 
            gap: '4px', 
            background: 'rgba(56, 189, 248, 0.12)', 
            color: '#38bdf8', 
            border: '1px solid rgba(56, 189, 248, 0.25)', 
            padding: '3px 8px', 
            borderRadius: '6px', 
            fontSize: '0.72rem', 
            fontWeight: 600 
          }}>
            <RefreshCw size={12} /> Patch
          </span>
        );
      case 'up_to_date':
      default:
        return (
          <span style={{ 
            display: 'inline-flex', 
            alignItems: 'center', 
            gap: '4px', 
            background: 'rgba(16, 185, 129, 0.12)', 
            color: '#10b981', 
            border: '1px solid rgba(16, 185, 129, 0.25)', 
            padding: '3px 8px', 
            borderRadius: '6px', 
            fontSize: '0.72rem', 
            fontWeight: 600 
          }}>
            <CheckCircle2 size={12} /> Al Día
          </span>
        );
    }
  };

  const scoreVal = data?.score ?? 100.0;
  const isHealthy = scoreVal >= 80;
  const isWarning = scoreVal >= 50 && scoreVal < 80;
  const scoreColor = isHealthy ? 'var(--accent-emerald)' : isWarning ? 'var(--accent-amber)' : 'var(--accent-rose)';

  return (
    <div 
      className="modal-dialog-container"
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(5, 7, 15, 0.75)',
        backdropFilter: 'blur(8px)',
        zIndex: 9999,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px',
      }}
      onClick={onClose}
    >
      <div
        className="glass-card"
        style={{
          width: '100%',
          maxWidth: '900px',
          maxHeight: '90vh',
          display: 'flex',
          flexDirection: 'column',
          backgroundColor: 'rgba(17, 24, 39, 0.95)',
          border: '1px solid rgba(255, 255, 255, 0.12)',
          borderRadius: '16px',
          boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.7)',
          overflow: 'hidden',
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '20px 24px',
          borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{
              background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(168, 85, 247, 0.2))',
              padding: '10px',
              borderRadius: '12px',
              border: '1px solid rgba(99, 102, 241, 0.3)',
              display: 'flex',
              flexShrink: 0,
            }}>
              <Boxes size={22} color="var(--accent-indigo)" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.2rem', fontWeight: 800, margin: 0 }}>
                Auditoría de Control de Versiones y Dependencias
              </h3>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: 0, marginTop: '2px' }}>
                Detección de compatibilidad, obsolescencia y propuestas de actualización
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: 'transparent',
              border: 'none',
              color: 'var(--text-muted)',
              cursor: 'pointer',
              padding: '6px',
              borderRadius: '8px',
              display: 'flex',
            }}
          >
            <X size={20} />
          </button>
        </div>

        {/* Top Summary Bar */}
        <div className="modal-summary-grid" style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))',
          gap: '12px',
          padding: '16px 24px',
          background: 'rgba(0, 0, 0, 0.25)',
          borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
        }}>
          <div style={{ padding: '8px 12px', borderRadius: '10px', background: 'rgba(255, 255, 255, 0.03)' }}>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block' }}>Score Salud</span>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: scoreColor }}>
              {scoreVal.toFixed(1)} <span style={{ fontSize: '0.75rem', fontWeight: 500 }}>/ 100</span>
            </span>
          </div>

          <div style={{ padding: '8px 12px', borderRadius: '10px', background: 'rgba(255, 255, 255, 0.03)' }}>
            <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', display: 'block' }}>Total Dependencias</span>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              {data?.total_dependencies ?? 0}
            </span>
          </div>

          <div style={{ padding: '8px 12px', borderRadius: '10px', background: 'rgba(16, 185, 129, 0.08)' }}>
            <span style={{ fontSize: '0.7rem', color: '#10b981', display: 'block' }}>Al Día</span>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: '#10b981' }}>
              {data?.up_to_date_count ?? 0}
            </span>
          </div>

          <div style={{ padding: '8px 12px', borderRadius: '10px', background: 'rgba(245, 158, 11, 0.08)' }}>
            <span style={{ fontSize: '0.7rem', color: '#f59e0b', display: 'block' }}>Desactualizadas</span>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: '#f59e0b' }}>
              {data?.outdated_count ?? 0}
            </span>
          </div>

          <div style={{ padding: '8px 12px', borderRadius: '10px', background: 'rgba(244, 63, 94, 0.08)' }}>
            <span style={{ fontSize: '0.7rem', color: '#f43f5e', display: 'block' }}>Incompatibles</span>
            <span style={{ fontSize: '1.25rem', fontWeight: 800, color: '#f43f5e' }}>
              {data?.incompatible_count ?? 0}
            </span>
          </div>
        </div>

        {/* Filter Controls */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          padding: '12px 24px',
          borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
          overflowX: 'auto',
        }}>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '4px', marginRight: '4px' }}>
            <Filter size={14} /> Filtro:
          </span>
          <button
            onClick={() => setFilterStatus('all')}
            style={{
              background: filterStatus === 'all' ? 'var(--accent-indigo)' : 'rgba(255, 255, 255, 0.05)',
              color: '#fff',
              border: 'none',
              padding: '5px 12px',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Todas ({dependencies.length})
          </button>
          <button
            onClick={() => setFilterStatus('incompatible')}
            style={{
              background: filterStatus === 'incompatible' ? '#f43f5e' : 'rgba(255, 255, 255, 0.05)',
              color: '#fff',
              border: 'none',
              padding: '5px 12px',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Incompatibles ({data?.incompatible_count ?? 0})
          </button>
          <button
            onClick={() => setFilterStatus('outdated')}
            style={{
              background: filterStatus === 'outdated' ? '#f59e0b' : 'rgba(255, 255, 255, 0.05)',
              color: '#fff',
              border: 'none',
              padding: '5px 12px',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Desactualizadas ({data?.outdated_count ?? 0})
          </button>
          <button
            onClick={() => setFilterStatus('major')}
            style={{
              background: filterStatus === 'major' ? '#e11d48' : 'rgba(255, 255, 255, 0.05)',
              color: '#fff',
              border: 'none',
              padding: '5px 12px',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Major Breaking ({data?.major_updates_count ?? 0})
          </button>
          <button
            onClick={() => setFilterStatus('up_to_date')}
            style={{
              background: filterStatus === 'up_to_date' ? '#10b981' : 'rgba(255, 255, 255, 0.05)',
              color: '#fff',
              border: 'none',
              padding: '5px 12px',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            Al Día ({data?.up_to_date_count ?? 0})
          </button>
        </div>

        {/* Content Body */}
        <div style={{ padding: '20px 24px', overflowY: 'auto', flex: 1, display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {isLoading ? (
            <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
              <RefreshCw className="spin" size={28} />
              <p style={{ marginTop: '12px' }}>Analizando dependencias del repositorio...</p>
            </div>
          ) : filteredDeps.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
              <CheckCircle2 size={36} color="var(--accent-emerald)" style={{ margin: '0 auto 12px' }} />
              <p style={{ fontWeight: 600, color: 'var(--text-primary)' }}>No se encontraron dependencias en este filtro.</p>
              <p style={{ fontSize: '0.8rem' }}>Todas las dependencias están optimizadas o no coinciden con la condición seleccionada.</p>
            </div>
          ) : (
            filteredDeps.map((dep, idx) => (
              <div
                key={`${dep.package_name}-${idx}`}
                style={{
                  background: 'rgba(255, 255, 255, 0.03)',
                  border: '1px solid rgba(255, 255, 255, 0.07)',
                  borderRadius: '12px',
                  padding: '16px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '10px',
                  transition: 'background 0.2s',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--text-primary)' }}>
                      {dep.package_name}
                    </span>
                    <span style={{ 
                      fontSize: '0.68rem', 
                      background: 'rgba(255, 255, 255, 0.08)', 
                      padding: '2px 6px', 
                      borderRadius: '4px',
                      color: 'var(--text-muted)'
                    }}>
                      {dep.ecosystem.toUpperCase()} • {dep.source_file}
                    </span>
                  </div>

                  <div>{getStatusBadge(dep.status)}</div>
                </div>

                {/* Version comparison row */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flexWrap: 'wrap', fontSize: '0.82rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Instalada / Declarada:</span>
                    <code style={{ background: 'rgba(0, 0, 0, 0.4)', padding: '2px 6px', borderRadius: '4px', color: '#f87171' }}>
                      {dep.current_version}
                    </code>
                  </div>

                  <span style={{ color: 'var(--text-muted)' }}>➔</span>

                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ color: 'var(--text-muted)' }}>Propuesta / Recomendada:</span>
                    <code style={{ background: 'rgba(0, 0, 0, 0.4)', padding: '2px 6px', borderRadius: '4px', color: '#34d399', fontWeight: 700 }}>
                      {dep.recommended_version}
                    </code>
                  </div>
                </div>

                {/* Reason */}
                {dep.reason && (
                  <p style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', margin: 0, lineHeight: 1.4 }}>
                    <b>Motivo / Compatibilidad:</b> {dep.reason}
                  </p>
                )}

                {/* Command row */}
                {dep.upgrade_command && dep.status !== 'up_to_date' && (
                  <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    background: 'rgba(0, 0, 0, 0.35)',
                    padding: '6px 12px',
                    borderRadius: '8px',
                    border: '1px solid rgba(255, 255, 255, 0.05)',
                  }}>
                    <code style={{ fontSize: '0.75rem', color: '#a5b4fc', fontFamily: 'monospace' }}>
                      {dep.upgrade_command}
                    </code>

                    <button
                      onClick={() => handleCopyCommand(dep.upgrade_command, idx)}
                      style={{
                        background: copiedIndex === idx ? 'rgba(16, 185, 129, 0.2)' : 'rgba(255, 255, 255, 0.08)',
                        color: copiedIndex === idx ? '#10b981' : 'var(--text-primary)',
                        border: 'none',
                        borderRadius: '6px',
                        padding: '4px 8px',
                        fontSize: '0.72rem',
                        cursor: 'pointer',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '4px',
                      }}
                    >
                      {copiedIndex === idx ? <Check size={12} /> : <Copy size={12} />}
                      {copiedIndex === idx ? 'Copiado' : 'Copiar'}
                    </button>
                  </div>
                )}
              </div>
            ))
          )}
        </div>

        {/* Footer */}
        <div style={{
          padding: '14px 24px',
          borderTop: '1px solid rgba(255, 255, 255, 0.08)',
          display: 'flex',
          justifyContent: 'flex-end',
          background: 'rgba(0, 0, 0, 0.2)',
        }}>
          <button
            onClick={onClose}
            className="btn btn-secondary"
            style={{ padding: '8px 18px', fontSize: '0.82rem' }}
          >
            Cerrar
          </button>
        </div>
      </div>
    </div>
  );
};
