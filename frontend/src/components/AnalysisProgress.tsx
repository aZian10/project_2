import React from 'react';
import { CheckCircle2, Loader2, AlertCircle } from 'lucide-react';

interface ProgressEvent {
  step: string;
  progress: number;
  message: string;
  global_score?: number;
}

interface AnalysisProgressProps {
  currentEvent: ProgressEvent | null;
}

const PIPELINE_STEPS = [
  { id: 'cloning', label: '1. Clonando Repo' },
  { id: 'static_analysis', label: '2. AST & Métricas' },
  { id: 'rag_retrieval', label: '3. Rúbrica RAG' },
  { id: 'rag_evaluation', label: '4. Evaluación SOLID' },
  { id: 'generating_docs', label: '5. Generando ADRs' },
  { id: 'completed', label: '6. Finalizado' },
];

export const AnalysisProgress: React.FC<AnalysisProgressProps> = ({ currentEvent }) => {
  if (!currentEvent) return null;

  const currentStep = currentEvent.step || 'cloning';
  const progressPct = currentEvent.progress || 10;
  const isFailed = currentStep === 'failed';

  return (
    <div className="glass-card" style={{ padding: '24px', marginBottom: '24px', border: '1px solid rgba(99, 102, 241, 0.3)', boxShadow: '0 0 30px rgba(99, 102, 241, 0.15)' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {/* Header */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            {isFailed ? (
              <AlertCircle size={22} color="var(--accent-rose)" />
            ) : currentStep === 'completed' ? (
              <CheckCircle2 size={22} color="var(--accent-emerald)" />
            ) : (
              <Loader2 size={22} color="var(--accent-indigo)" style={{ animation: 'spin 1s linear infinite' }} />
            )}
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>
                {isFailed ? 'Error en el Análisis' : currentStep === 'completed' ? 'Auditoría Finalizada' : 'Pipeline de Agentes en Ejecución'}
              </h3>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>{currentEvent.message}</p>
            </div>
          </div>

          <span style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--accent-indigo)' }}>
            {progressPct}%
          </span>
        </div>

        {/* Progress Bar */}
        <div style={{ width: '100%', height: '8px', background: 'rgba(0, 0, 0, 0.4)', borderRadius: '9999px', overflow: 'hidden' }}>
          <div
            style={{
              width: `${progressPct}%`,
              height: '100%',
              background: isFailed
                ? 'var(--accent-rose)'
                : 'linear-gradient(90deg, #6366f1 0%, #8b5cf6 50%, #10b981 100%)',
              transition: 'width 0.4s ease',
              boxShadow: '0 0 12px rgba(99, 102, 241, 0.5)',
            }}
          />
        </div>

        {/* Stepper Checklist */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '10px', marginTop: '8px' }}>
          {PIPELINE_STEPS.map((st, idx) => {
            const stepOrder = ['cloning', 'static_analysis', 'rag_retrieval', 'rag_evaluation', 'generating_docs', 'completed'];
            const currentIdx = stepOrder.indexOf(currentStep);
            const isDone = currentIdx > idx || currentStep === 'completed';
            const isCurrent = currentIdx === idx && currentStep !== 'completed';

            return (
              <div
                key={st.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  padding: '8px 12px',
                  borderRadius: '10px',
                  background: isCurrent ? 'rgba(99, 102, 241, 0.15)' : 'rgba(255, 255, 255, 0.02)',
                  border: isCurrent ? '1px solid rgba(99, 102, 241, 0.4)' : '1px solid var(--border-color)',
                  fontSize: '0.78rem',
                  fontWeight: isCurrent ? 700 : 500,
                  color: isDone ? 'var(--accent-emerald)' : isCurrent ? '#ffffff' : 'var(--text-muted)',
                }}
              >
                {isDone ? (
                  <CheckCircle2 size={14} color="var(--accent-emerald)" />
                ) : isCurrent ? (
                  <Loader2 size={14} color="var(--accent-indigo)" style={{ animation: 'spin 1s linear infinite' }} />
                ) : (
                  <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--text-muted)' }} />
                )}
                <span>{st.label}</span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
