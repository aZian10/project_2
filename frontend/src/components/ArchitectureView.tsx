import React from 'react';
import { Layers, AlertOctagon, CheckCircle2, ArrowRight } from 'lucide-react';
import { ArchitectureData } from '../services/api';

interface ArchitectureViewProps {
  architecture: ArchitectureData | null;
}

export const ArchitectureView: React.FC<ArchitectureViewProps> = ({ architecture }) => {
  if (!architecture) {
    return (
      <div className="glass-card" style={{ padding: '32px', textAlign: 'center' }}>
        <Layers size={36} color="var(--text-muted)" style={{ margin: '0 auto 12px' }} />
        <h4 style={{ fontSize: '1rem', fontWeight: 700 }}>Sin análisis arquitectónico disponible</h4>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>Ejecuta una auditoría sobre el repositorio para ver el grafo de dependencias.</p>
      </div>
    );
  }

  const hasCycles = architecture.has_circular_dependencies;
  const cycles = architecture.ciclos_detectados || [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Overview Card */}
      <div className="glass-card" style={{ padding: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Layers size={22} color="var(--accent-indigo)" />
            <div>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700 }}>Resumen de Arquitectura y Grafo de Módulos</h3>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>{architecture.resumen}</p>
            </div>
          </div>

          <span className={`badge ${hasCycles ? 'badge-critical' : 'badge-success'}`}>
            {hasCycles ? 'Dependencias Circulares Detectadas' : 'Grafo Acíclico (DAG)'}
          </span>
        </div>

        {/* Circular Dependency Warning Alert */}
        {hasCycles ? (
          <div style={{ background: 'rgba(244, 63, 94, 0.08)', border: '1px solid rgba(244, 63, 94, 0.3)', borderRadius: '12px', padding: '16px', marginTop: '12px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <AlertOctagon size={20} color="var(--accent-rose)" />
              <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fda4af' }}>
                ¡Alerta Arquitectónica! Ciclos de Importación Detectados ({cycles.length})
              </h4>
            </div>
            <p style={{ fontSize: '0.82rem', color: '#e2e8f0', marginBottom: '12px' }}>
              Los siguientes módulos forman bucles cerrados de dependencia. Esto viola el principio <strong>Acyclic Dependencies Principle (ADP)</strong> y bloquea el desacoplamiento:
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {cycles.map((cycle, idx) => (
                <div key={idx} style={{ background: 'rgba(0, 0, 0, 0.4)', padding: '10px 14px', borderRadius: '8px', fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: '#f8fafc', display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  {cycle.map((mod, mIdx) => (
                    <React.Fragment key={mIdx}>
                      <span style={{ color: mIdx === 0 || mIdx === cycle.length - 1 ? '#fda4af' : 'var(--accent-cyan)', fontWeight: 600 }}>
                        {mod}
                      </span>
                      {mIdx < cycle.length - 1 && <ArrowRight size={14} color="var(--accent-rose)" />}
                    </React.Fragment>
                  ))}
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div style={{ background: 'rgba(16, 185, 129, 0.06)', border: '1px solid rgba(16, 185, 129, 0.2)', borderRadius: '12px', padding: '14px', marginTop: '12px', display: 'flex', alignItems: 'center', gap: '10px' }}>
            <CheckCircle2 size={18} color="var(--accent-emerald)" />
            <span style={{ fontSize: '0.85rem', color: '#d1fae5' }}>
              No se detectaron dependencias circulares. La dirección del flujo entre capas es acíclica.
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
