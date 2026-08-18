import React, { useState } from 'react';
import { GitBranch, Play, Search, FolderGit2, RefreshCw } from 'lucide-react';
import { RepoItem } from '../services/api';

interface RepoSelectorProps {
  repos: RepoItem[];
  selectedRepoId: string | null;
  onSelectRepo: (repoId: string) => void;
  onTriggerAnalysis: (repoUrl: string, branch: string) => void;
  isAnalyzing: boolean;
}

export const RepoSelector: React.FC<RepoSelectorProps> = ({
  repos,
  selectedRepoId,
  onSelectRepo,
  onTriggerAnalysis,
  isAnalyzing,
}) => {
  const [url, setUrl] = useState('');
  const [branch, setBranch] = useState('main');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;
    onTriggerAnalysis(url.trim(), branch.trim() || 'main');
  };

  return (
    <div className="glass-card" style={{ padding: '24px', marginBottom: '24px' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Header & Quick Select */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FolderGit2 size={20} color="var(--accent-indigo)" />
              Repositorio de Código
            </h2>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Pega la URL de GitHub / GitLab o selecciona un repositorio conectado
            </p>
          </div>

          {repos.length > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Cambiar repo:</span>
              <select
                value={selectedRepoId || ''}
                onChange={(e) => onSelectRepo(e.target.value)}
                style={{
                  background: 'rgba(0, 0, 0, 0.4)',
                  color: 'var(--text-primary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '10px',
                  padding: '8px 14px',
                  fontSize: '0.85rem',
                  outline: 'none',
                  cursor: 'pointer',
                }}
              >
                {repos.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.name} ({r.last_global_score ? `${r.last_global_score}/100` : 'Sin score'})
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Input Form */}
        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '320px', position: 'relative' }}>
            <Search size={18} color="var(--text-muted)" style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)' }} />
            <input
              type="text"
              placeholder="https://github.com/usuario/nombre-del-repositorio"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              style={{
                width: '100%',
                padding: '12px 16px 12px 42px',
                background: 'rgba(0, 0, 0, 0.35)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                color: 'var(--text-primary)',
                fontSize: '0.9rem',
                outline: 'none',
              }}
            />
          </div>

          <div style={{ width: '150px', position: 'relative' }}>
            <GitBranch size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)' }} />
            <input
              type="text"
              placeholder="main"
              value={branch}
              onChange={(e) => setBranch(e.target.value)}
              style={{
                width: '100%',
                padding: '12px 16px 12px 38px',
                background: 'rgba(0, 0, 0, 0.35)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                color: 'var(--text-primary)',
                fontSize: '0.9rem',
                outline: 'none',
              }}
            />
          </div>

          <button
            type="submit"
            disabled={isAnalyzing || !url.trim()}
            className="btn-primary"
            style={{ padding: '12px 24px' }}
          >
            {isAnalyzing ? (
              <>
                <RefreshCw size={18} className="animate-spin" />
                Analizando...
              </>
            ) : (
              <>
                <Play size={18} fill="#ffffff" />
                Ejecutar Auditoría
              </>
            )}
          </button>
        </form>
      </div>
    </div>
  );
};
