import React, { useState } from 'react';
import { Send, Bot, User, Sparkles, BookOpen, Loader2 } from 'lucide-react';
import { api } from '../services/api';

interface ChatPanelProps {
  repoId: string | null;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  cited_sources?: string[];
  timestamp: Date;
}

export const ChatPanel: React.FC<ChatPanelProps> = ({ repoId }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      content: '¡Hola! Soy CodeSentinel AI. Puedes preguntarme sobre las métricas de este repositorio, por qué se violó algún principio SOLID, o cómo solucionar las dependencias circulares.',
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const quickQuestions = [
    '¿Cuáles son las violaciones de principios SOLID detectadas?',
    '¿Cómo puedo solucionar las dependencias circulares?',
    '¿Qué funciones tienen la mayor complejidad ciclomática?',
  ];

  const handleSend = async (textToSend?: string) => {
    const text = textToSend || input;
    if (!text.trim() || !repoId || isLoading) return;

    const userMsg: Message = {
      role: 'user',
      content: text,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await api.sendChatMessage(repoId, text);
      const botMsg: Message = {
        role: 'assistant',
        content: response.response,
        cited_sources: response.cited_sources,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: 'Lo siento, ocurrió un error al consultar el sistema RAG.',
          timestamp: new Date(),
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="glass-card" style={{ padding: '20px', display: 'flex', flexDirection: 'column', height: '600px', maxHeight: '80vh', width: '100%' }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingBottom: '14px', borderBottom: '1px solid var(--border-color)', marginBottom: '14px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ background: 'linear-gradient(135deg, var(--accent-indigo), var(--accent-violet))', padding: '8px', borderRadius: '10px', display: 'flex' }}>
            <Bot size={20} color="#ffffff" />
          </div>
          <div>
            <h3 style={{ fontSize: '1rem', fontWeight: 700 }}>Chat Contextual RAG sobre el Repositorio</h3>
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Preguntas ancladas en la base de conocimiento y el historial de análisis</p>
          </div>
        </div>
      </div>

      {/* Suggested Quick Questions */}
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '14px' }}>
        {quickQuestions.map((q, idx) => (
          <button
            key={idx}
            onClick={() => handleSend(q)}
            disabled={isLoading || !repoId}
            style={{
              background: 'rgba(255, 255, 255, 0.04)',
              border: '1px solid var(--border-color)',
              borderRadius: '9999px',
              padding: '6px 12px',
              fontSize: '0.74rem',
              color: 'var(--text-secondary)',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
            }}
          >
            <Sparkles size={12} color="var(--accent-indigo)" />
            <span>{q}</span>
          </button>
        ))}
      </div>

      {/* Messages Scroll Area */}
      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '14px', paddingRight: '4px' }}>
        {messages.map((m, idx) => {
          const isBot = m.role === 'assistant';
          return (
            <div
              key={idx}
              style={{
                display: 'flex',
                gap: '10px',
                alignSelf: isBot ? 'flex-start' : 'flex-end',
                maxWidth: '92%',
              }}
            >
              {isBot && (
                <div style={{ width: '30px', height: '30px', borderRadius: '8px', background: 'rgba(99, 102, 241, 0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <Bot size={16} color="var(--accent-indigo)" />
                </div>
              )}

              <div
                style={{
                  background: isBot ? 'rgba(255, 255, 255, 0.05)' : 'linear-gradient(135deg, var(--accent-indigo), var(--accent-violet))',
                  border: isBot ? '1px solid var(--border-color)' : 'none',
                  borderRadius: '14px',
                  padding: '12px 16px',
                  fontSize: '0.86rem',
                  lineHeight: 1.6,
                  color: '#ffffff',
                  wordBreak: 'break-word',
                  overflowWrap: 'break-word',
                }}
              >
                <div style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>{m.content}</div>

                {m.cited_sources && m.cited_sources.length > 0 && (
                  <div style={{ marginTop: '10px', paddingTop: '8px', borderTop: '1px solid rgba(255, 255, 255, 0.1)', display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                    <BookOpen size={12} color="var(--accent-cyan)" />
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Fuentes RAG:</span>
                    {m.cited_sources.map((src, sIdx) => (
                      <span key={sIdx} className="badge badge-info" style={{ fontSize: '0.65rem' }}>
                        {src}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {!isBot && (
                <div style={{ width: '32px', height: '32px', borderRadius: '8px', background: 'rgba(255, 255, 255, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <User size={16} color="#ffffff" />
                </div>
              )}
            </div>
          );
        })}

        {isLoading && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
            <Loader2 size={16} className="animate-spin" color="var(--accent-indigo)" />
            Consultando rúbrica RAG y métricas...
          </div>
        )}
      </div>

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        style={{ display: 'flex', gap: '10px', marginTop: '16px' }}
      >
        <input
          type="text"
          placeholder={repoId ? 'Escribe una pregunta sobre el código o la arquitectura...' : 'Selecciona un repositorio primero'}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={!repoId || isLoading}
          style={{
            flex: 1,
            padding: '12px 16px',
            background: 'rgba(0, 0, 0, 0.35)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            color: 'var(--text-primary)',
            fontSize: '0.88rem',
            outline: 'none',
          }}
        />

        <button
          type="submit"
          disabled={!repoId || !input.trim() || isLoading}
          className="btn-primary"
          style={{ padding: '0 20px' }}
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  );
};
