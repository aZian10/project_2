import React, { useState } from 'react';
import { GitBranch, Play, Search, FolderGit2, RefreshCw, Trash2, AlertTriangle, X } from 'lucide-react';
import { RepoItem } from '../services/api';

interface RepoSelectorProps {
  repos: RepoItem[];
  selectedRepoId: string | null;
  onSelectRepo: (repoId: string) => void;
  onTriggerAnalysis: (repoUrl: string, branch: string) => void;
  onDeleteRepo?: (repoId: string) => Promise<void>;
  isAnalyzing: boolean;
}

export const RepoSelector: React.FC<RepoSelectorProps> = ({
  repos,
  selectedRepoId,
  onSelectRepo,
  onTriggerAnalysis,
  onDeleteRepo,
  isAnalyzing,
}) => {
  const [url, setUrl] = useState('');
  const [branch, setBranch] = useState('main');
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const selectedRepo = repos.find((r) => r.id === selectedRepoId);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!url.trim()) return;
    onTriggerAnalysis(url.trim(), branch.trim() || 'main');
  };

  const handleConfirmDelete = async () => {
    if (!selectedRepoId || !onDeleteRepo) return;
    setIsDeleting(true);
    try {
      await onDeleteRepo(selectedRepoId);
      setIsDeleteModalOpen(false);
    } catch (err) {
      console.error('Error al eliminar repositorio', err);
      alert('Error al eliminar el repositorio.');
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <>
      <div className="glass-card repo-selector-card">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {/* Header & Quick Select */}
          <div className="repo-selector-header">
            <div>
              <h2 style={{ fontSize: '1.1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px', margin: 0 }}>
                <FolderGit2 size={20} color="var(--accent-indigo)" />
                Repositorio de Código
              </h2>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', margin: 0, marginTop: '2px' }}>
                Pega la URL de GitHub / GitLab o selecciona un repositorio analizado
              </p>
            </div>

            {repos.length > 0 && (
              <div className="repo-dropdown-group">
                <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', whiteSpace: 'nowrap' }}>Cambiar repo:</span>
                <select
                  value={selectedRepoId || ''}
                  onChange={(e) => onSelectRepo(e.target.value)}
                  className="repo-select-input"
                >
                  {repos.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name} ({r.last_global_score !== null && r.last_global_score !== undefined ? `${r.last_global_score}/100` : 'Sin score'})
                    </option>
                  ))}
                </select>

                {onDeleteRepo && selectedRepo && (
                  <button
                    type="button"
                    onClick={() => setIsDeleteModalOpen(true)}
                    title={`Eliminar repositorio ${selectedRepo.name}`}
                    className="btn-delete-repo"
                    style={{
                      background: 'rgba(244, 63, 94, 0.12)',
                      color: '#fb7185',
                      border: '1px solid rgba(244, 63, 94, 0.25)',
                      padding: '8px 12px',
                      borderRadius: '10px',
                      cursor: 'pointer',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      fontSize: '0.8rem',
                      fontWeight: 600,
                      transition: 'all 0.2s ease',
                      flexShrink: 0,
                    }}
                  >
                    <Trash2 size={15} />
                    <span className="btn-delete-label">Eliminar</span>
                  </button>
                )}
              </div>
            )}
          </div>

          {/* Input Form */}
          <form onSubmit={handleSubmit} className="repo-form-group">
            <div className="repo-url-wrapper">
              <Search size={18} color="var(--text-muted)" style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)' }} />
              <input
                type="text"
                placeholder="https://github.com/usuario/nombre-del-repositorio"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                className="repo-text-input"
              />
            </div>

            <div className="repo-branch-wrapper">
              <GitBranch size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)' }} />
              <input
                type="text"
                placeholder="main"
                value={branch}
                onChange={(e) => setBranch(e.target.value)}
                className="repo-text-input repo-branch-input"
              />
            </div>

            <button
              type="submit"
              disabled={isAnalyzing || !url.trim()}
              className="btn-primary repo-submit-btn"
            >
              {isAnalyzing ? (
                <>
                  <RefreshCw size={18} className="animate-spin" />
                  <span>Analizando...</span>
                </>
              ) : (
                <>
                  <Play size={18} fill="#ffffff" />
                  <span>Ejecutar Auditoría</span>
                </>
              )}
            </button>
          </form>
        </div>
      </div>

      {/* Confirmation Modal for Repo Deletion */}
      {isDeleteModalOpen && selectedRepo && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(5, 7, 15, 0.8)',
            backdropFilter: 'blur(8px)',
            zIndex: 10000,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '16px',
          }}
          onClick={() => !isDeleting && setIsDeleteModalOpen(false)}
        >
          <div
            className="glass-card"
            style={{
              width: '100%',
              maxWidth: '460px',
              backgroundColor: 'rgba(17, 24, 39, 0.98)',
              border: '1px solid rgba(244, 63, 94, 0.3)',
              borderRadius: '16px',
              padding: '24px',
              boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.8), 0 0 30px rgba(244, 63, 94, 0.15)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{
                  background: 'rgba(244, 63, 94, 0.15)',
                  padding: '10px',
                  borderRadius: '12px',
                  border: '1px solid rgba(244, 63, 94, 0.3)',
                  display: 'flex',
                  color: '#fb7185',
                }}>
                  <AlertTriangle size={22} />
                </div>
                <div>
                  <h3 style={{ fontSize: '1.1rem', fontWeight: 800, margin: 0, color: 'var(--text-primary)' }}>
                    ¿Eliminar repositorio?
                  </h3>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', margin: 0, marginTop: '2px' }}>
                    Esta acción es irreversible
                  </p>
                </div>
              </div>
              <button
                onClick={() => !isDeleting && setIsDeleteModalOpen(false)}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: 'var(--text-muted)',
                  cursor: 'pointer',
                  padding: '4px',
                  display: 'flex',
                }}
              >
                <X size={18} />
              </button>
            </div>

            <p style={{ fontSize: '0.88rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '16px' }}>
              Estás a punto de eliminar el repositorio <b>{selectedRepo.name}</b> (<code>{selectedRepo.url}</code>).
              Se borrarán permanentemente todos sus análisis históricos, métricas de los 8 criterios, hallazgos, diagramas de arquitectura y documentación viva (ADRs).
            </p>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '20px' }}>
              <button
                type="button"
                onClick={() => setIsDeleteModalOpen(false)}
                disabled={isDeleting}
                className="btn-secondary"
                style={{ padding: '8px 16px', fontSize: '0.85rem' }}
              >
                Cancelar
              </button>
              <button
                type="button"
                onClick={handleConfirmDelete}
                disabled={isDeleting}
                style={{
                  background: 'linear-gradient(135deg, #e11d48 0%, #be123c 100%)',
                  color: '#ffffff',
                  border: 'none',
                  padding: '8px 18px',
                  borderRadius: '10px',
                  fontWeight: 600,
                  fontSize: '0.85rem',
                  cursor: isDeleting ? 'not-allowed' : 'pointer',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 0 15px rgba(244, 63, 94, 0.3)',
                  opacity: isDeleting ? 0.6 : 1,
                }}
              >
                {isDeleting ? (
                  <>
                    <RefreshCw size={14} className="animate-spin" />
                    Eliminando...
                  </>
                ) : (
                  <>
                    <Trash2 size={14} />
                    Confirmar Eliminación
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
