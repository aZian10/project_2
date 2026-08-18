import React from 'react';
import { FileDown, Loader2 } from 'lucide-react';

interface ScoreGaugeProps {
  score: number | null;
  lastAnalyzedAt?: string;
  totalFindings: number;
  onDownloadPdf?: () => void;
  isDownloadingPdf?: boolean;
}

export const ScoreGauge: React.FC<ScoreGaugeProps> = ({ 
  score, 
  lastAnalyzedAt, 
  totalFindings,
  onDownloadPdf,
  isDownloadingPdf,
}) => {
  const currentScore = score ?? 0;
  const isHealthy = currentScore >= 80;
  const isWarning = currentScore >= 60 && currentScore < 80;

  const color = isHealthy ? 'var(--accent-emerald)' : isWarning ? 'var(--accent-amber)' : 'var(--accent-rose)';
  const statusLabel = isHealthy ? 'Excelente / Saludable' : isWarning ? 'Riesgo Moderado' : 'Deuda Técnica Crítica';

  // SVG Circular Gauge calculation
  const radius = 64;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (currentScore / 100) * circumference;

  return (
    <div className="glass-card" style={{ padding: '28px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '24px' }}>
      {/* Left Info */}
      <div style={{ flex: 1, minWidth: '260px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
          <span className={`badge ${isHealthy ? 'badge-success' : isWarning ? 'badge-warning' : 'badge-critical'}`}>
            {statusLabel}
          </span>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            {lastAnalyzedAt ? `Actualizado: ${new Date(lastAnalyzedAt).toLocaleTimeString()}` : 'Listo para escanear'}
          </span>
        </div>

        <h2 style={{ fontSize: '1.75rem', fontWeight: 800, marginBottom: '8px', letterSpacing: '-0.02em' }}>
          Score Global de Salud
        </h2>
        <p style={{ fontSize: '0.88rem', color: 'var(--text-secondary)', maxWidth: '440px', lineHeight: 1.6 }}>
          Puntaje ponderado de los 8 criterios de calidad (SOLID, Complejidad Ciclomática, Mantenibilidad, Duplicación, Arquitectura y Clean Code).
        </p>

        <div style={{ display: 'flex', alignItems: 'center', gap: '14px', marginTop: '16px', flexWrap: 'wrap' }}>
          <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '8px 16px', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block' }}>Hallazgos Totales</span>
            <span style={{ fontSize: '1.2rem', fontWeight: 700, color: totalFindings > 0 ? 'var(--accent-amber)' : 'var(--accent-emerald)' }}>
              {totalFindings}
            </span>
          </div>

          <div style={{ background: 'rgba(255, 255, 255, 0.03)', padding: '8px 16px', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'block' }}>Umbral Aceptable</span>
            <span style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--text-primary)' }}>
              ≥ 70 / 100
            </span>
          </div>

          {score !== null && onDownloadPdf && (
            <button
              onClick={onDownloadPdf}
              disabled={isDownloadingPdf}
              className="btn-secondary"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 16px',
                background: 'rgba(99, 102, 241, 0.15)',
                border: '1px solid rgba(99, 102, 241, 0.4)',
                color: '#ffffff',
                fontWeight: 600,
                borderRadius: '12px',
                cursor: 'pointer',
              }}
            >
              {isDownloadingPdf ? (
                <>
                  <Loader2 size={16} className="animate-spin" color="var(--accent-indigo)" />
                  Generando PDF...
                </>
              ) : (
                <>
                  <FileDown size={16} color="var(--accent-indigo)" />
                  Descargar Informe PDF
                </>
              )}
            </button>
          )}
        </div>
      </div>

      {/* Right Circular Gauge */}
      <div style={{ position: 'relative', width: '160px', height: '160px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <svg width="160" height="160" style={{ transform: 'rotate(-90deg)' }}>
          {/* Background circle */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            stroke="rgba(255, 255, 255, 0.06)"
            strokeWidth="12"
            fill="transparent"
          />
          {/* Animated progress circle */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            stroke={color}
            strokeWidth="12"
            fill="transparent"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            style={{ transition: 'stroke-dashoffset 0.8s ease, stroke 0.4s ease' }}
          />
        </svg>

        {/* Inner Score Number */}
        <div style={{ position: 'absolute', textAlign: 'center' }}>
          <span style={{ fontSize: '2.2rem', fontWeight: 800, color: '#ffffff', display: 'block', lineHeight: 1 }}>
            {score !== null ? score : '--'}
          </span>
          <span style={{ fontSize: '0.75rem', fontWeight: 600, color: color, textTransform: 'uppercase' }}>
            / 100 PTS
          </span>
        </div>
      </div>
    </div>
  );
};
