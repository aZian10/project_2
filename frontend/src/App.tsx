import React, { useState, useEffect } from 'react';
import { 
  Layers, 
  AlertTriangle, 
  BookOpen, 
  MessageSquareCode, 
  LayoutDashboard
} from 'lucide-react';
import { 
  api, 
  RepoItem, 
  MetricItem, 
  FindingItem, 
  ArchitectureData, 
  KnowledgeDocument,
  DependencyAuditResponse
} from './services/api';
import { Navbar } from './components/Navbar';
import { RepoSelector } from './components/RepoSelector';
import { AnalysisProgress } from './components/AnalysisProgress';
import { ScoreGauge } from './components/ScoreGauge';
import { MetricsDashboard } from './components/MetricsDashboard';
import { FindingsPanel } from './components/FindingsPanel';
import { ArchitectureView } from './components/ArchitectureView';
import { KnowledgeDocsView } from './components/KnowledgeDocsView';
import { ChatPanel } from './components/ChatPanel';
import { DependenciesModal } from './components/DependenciesModal';

type TabType = 'overview' | 'findings' | 'architecture' | 'knowledge' | 'chat';

export const App: React.FC = () => {
  const [systemStatus, setSystemStatus] = useState<string>('connecting');
  const [repos, setRepos] = useState<RepoItem[]>([]);
  const [selectedRepoId, setSelectedRepoId] = useState<string | null>(null);
  
  // Repo state
  const [metrics, setMetrics] = useState<MetricItem[]>([]);
  const [globalScore, setGlobalScore] = useState<number | null>(null);
  const [lastAnalyzedAt, setLastAnalyzedAt] = useState<string | undefined>(undefined);
  const [findings, setFindings] = useState<FindingItem[]>([]);
  const [architecture, setArchitecture] = useState<ArchitectureData | null>(null);
  const [knowledgeDocs, setKnowledgeDocs] = useState<KnowledgeDocument[]>([]);

  // Pipeline state
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);
  const [currentProgressEvent, setCurrentProgressEvent] = useState<any>(null);
  const [isDownloadingPdf, setIsDownloadingPdf] = useState<boolean>(false);

  // Dependencies modal state
  const [isDependenciesModalOpen, setIsDependenciesModalOpen] = useState<boolean>(false);
  const [dependenciesData, setDependenciesData] = useState<DependencyAuditResponse | null>(null);
  const [isLoadingDependencies, setIsLoadingDependencies] = useState<boolean>(false);

  // Active tab
  const [activeTab, setActiveTab] = useState<TabType>('overview');

  // 1. Cargar Estado Inicial del Backend
  useEffect(() => {
    loadHealthAndRepos();
  }, []);

  const loadHealthAndRepos = async () => {
    try {
      const health = await api.getHealth();
      setSystemStatus(health.status || 'healthy');

      const repoList = await api.getRepos();
      setRepos(repoList);

      if (repoList.length > 0 && !selectedRepoId) {
        setSelectedRepoId(repoList[0].id);
      }
    } catch (e) {
      console.error('Error loading initial data', e);
      setSystemStatus('error');
    }
  };

  // 2. Cargar Datos del Repositorio Seleccionado
  useEffect(() => {
    if (selectedRepoId) {
      loadRepoData(selectedRepoId);
    }
  }, [selectedRepoId]);

  const loadRepoData = async (repoId: string) => {
    try {
      const [metricsRes, findingsRes, archRes, knowledgeRes] = await Promise.all([
        api.getLatestMetrics(repoId),
        api.getFindings(repoId),
        api.getArchitecture(repoId),
        api.getKnowledge(repoId),
      ]);

      setGlobalScore(metricsRes.global_score ?? null);
      setLastAnalyzedAt(metricsRes.analyzed_at);
      setMetrics(metricsRes.metrics || []);
      setFindings(findingsRes.findings || []);
      setArchitecture(archRes);
      setKnowledgeDocs(knowledgeRes.documents || []);
    } catch (e) {
      console.error('Error loading repo data', e);
    }
  };

  // 3. Disparar Análisis con Streaming SSE
  const handleTriggerAnalysis = async (repoUrl: string, branch: string) => {
    setIsAnalyzing(true);
    setCurrentProgressEvent({
      step: 'cloning',
      progress: 10,
      message: 'Iniciando pipeline de análisis...',
    });

    try {
      const job = await api.triggerAnalysis(repoUrl, branch);
      setSelectedRepoId(job.repo_id);

      // Conectar a Server-Sent Events (SSE)
      api.connectProgressStream(
        job.job_id,
        (eventData) => {
          setCurrentProgressEvent(eventData);

          if (eventData.step === 'completed') {
            setIsAnalyzing(false);
            loadHealthAndRepos();
            loadRepoData(job.repo_id);
          } else if (eventData.step === 'failed') {
            setIsAnalyzing(false);
          }
        },
        (err) => {
          console.error('SSE Error', err);
          setIsAnalyzing(false);
        }
      );
    } catch (e) {
      console.error('Error triggering analysis', e);
      setIsAnalyzing(false);
      setCurrentProgressEvent({
        step: 'failed',
        progress: 100,
        message: 'No se pudo iniciar el análisis. Verifica que el backend esté activo.',
      });
    }
  };

  // 4. Descargar Informe PDF
  // 4. Descargar Informe PDF
  const handleDownloadPdf = async () => {
    if (!selectedRepoId) return;
    const selectedRepo = repos.find((r) => r.id === selectedRepoId);
    const repoName = selectedRepo?.name || 'auditoria';
    setIsDownloadingPdf(true);
    try {
      await api.downloadPdfReport(selectedRepoId, repoName);
    } catch (err) {
      console.error('Error al descargar PDF', err);
      alert('Error al generar el informe PDF.');
    } finally {
      setIsDownloadingPdf(false);
    }
  };

  // 5. Abrir Modal de Auditoría de Dependencias
  const handleOpenDependenciesModal = async () => {
    if (!selectedRepoId) return;
    setIsDependenciesModalOpen(true);
    setIsLoadingDependencies(true);
    try {
      const res = await api.getDependencies(selectedRepoId);
      setDependenciesData(res);
    } catch (e) {
      console.error('Error loading dependencies', e);
    } finally {
      setIsLoadingDependencies(false);
    }
  };

  // 6. Eliminar Repositorio Individualmente
  const handleDeleteRepo = async (repoId: string) => {
    try {
      await api.deleteRepo(repoId);
      const updatedRepos = await api.getRepos();
      setRepos(updatedRepos);

      if (selectedRepoId === repoId) {
        if (updatedRepos.length > 0) {
          setSelectedRepoId(updatedRepos[0].id);
        } else {
          setSelectedRepoId(null);
          setGlobalScore(null);
          setLastAnalyzedAt(undefined);
          setMetrics([]);
          setFindings([]);
          setArchitecture(null);
          setKnowledgeDocs([]);
        }
      }
    } catch (e) {
      console.error('Error al eliminar repositorio', e);
      throw e;
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', width: '100%', maxWidth: '100vw', overflowX: 'hidden' }}>
      <Navbar systemStatus={systemStatus} totalRepos={repos.length} />

      <main className="container main-content">
        {/* Repo Input Header */}
        <RepoSelector
          repos={repos}
          selectedRepoId={selectedRepoId}
          onSelectRepo={(id) => setSelectedRepoId(id)}
          onTriggerAnalysis={handleTriggerAnalysis}
          onDeleteRepo={handleDeleteRepo}
          isAnalyzing={isAnalyzing}
        />

        {/* Realtime Live SSE Pipeline Stepper */}
        {currentProgressEvent && (
          <AnalysisProgress currentEvent={currentProgressEvent} />
        )}

        {/* Navigation Tabs */}
        <div className="tabs-container">
          <button
            onClick={() => setActiveTab('overview')}
            className={`tab-button ${activeTab === 'overview' ? 'active' : ''}`}
          >
            <LayoutDashboard size={16} />
            Panel General
          </button>
          <button
            onClick={() => setActiveTab('findings')}
            className={`tab-button ${activeTab === 'findings' ? 'active' : ''}`}
          >
            <AlertTriangle size={16} />
            Hallazgos & SOLID ({findings.length})
          </button>
          <button
            onClick={() => setActiveTab('architecture')}
            className={`tab-button ${activeTab === 'architecture' ? 'active' : ''}`}
          >
            <Layers size={16} />
            Arquitectura & Ciclos
          </button>
          <button
            onClick={() => setActiveTab('knowledge')}
            className={`tab-button ${activeTab === 'knowledge' ? 'active' : ''}`}
          >
            <BookOpen size={16} />
            Documentación ADR ({knowledgeDocs.length})
          </button>
          <button
            onClick={() => setActiveTab('chat')}
            className={`tab-button ${activeTab === 'chat' ? 'active' : ''}`}
          >
            <MessageSquareCode size={16} />
            Chat RAG
          </button>
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
            <ScoreGauge
              score={globalScore}
              lastAnalyzedAt={lastAnalyzedAt}
              totalFindings={findings.length}
              onDownloadPdf={handleDownloadPdf}
              isDownloadingPdf={isDownloadingPdf}
            />
            <MetricsDashboard 
              metrics={metrics} 
              onOpenDependencies={handleOpenDependenciesModal} 
            />
            <FindingsPanel findings={findings.slice(0, 4)} />
          </div>
        )}

        {activeTab === 'findings' && <FindingsPanel findings={findings} />}

        {activeTab === 'architecture' && <ArchitectureView architecture={architecture} />}

        {activeTab === 'knowledge' && <KnowledgeDocsView documents={knowledgeDocs} />}

        {activeTab === 'chat' && <ChatPanel repoId={selectedRepoId} />}
      </main>

      {/* Dependencies Audit Modal */}
      <DependenciesModal
        isOpen={isDependenciesModalOpen}
        onClose={() => setIsDependenciesModalOpen(false)}
        data={dependenciesData}
        isLoading={isLoadingDependencies}
      />

      {/* Footer */}
      <footer style={{ borderTop: '1px solid var(--border-color)', padding: '24px 0', textAlign: 'center', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
        <p>CodeSentinel © 2026 — Plataforma Autónoma de Auditoría de Código Multi-lenguaje con RAG y LangGraph.</p>
      </footer>
    </div>
  );
};
