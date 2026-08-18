from typing import Dict, Any, List
from app.schemas.state import AnalysisState
from app.rag.retriever import get_knowledge_retriever


def rag_retrieval_node(state: AnalysisState) -> Dict[str, Any]:
    """Nodo 3: Recupera la rúbrica RAG adecuada según los hallazgos y características del repositorio."""
    retriever = get_knowledge_retriever()
    rag_chunks: List[Dict[str, Any]] = []

    # 1. Recuperar rúbrica de SOLID
    solid_chunks = retriever.retrieve_rubric(
        criterion="solid_principles",
        query="responsabilidad unica open closed liskov dependency inversion inyeccion dependencias",
        top_k=2
    )
    rag_chunks.extend(solid_chunks)

    # 2. Recuperar rúbrica de Clean Code
    clean_chunks = retriever.retrieve_rubric(
        criterion="clean_code",
        query="nombres descriptivos funciones pequenas manejo limpio excepciones efectos secundarios",
        top_k=2
    )
    rag_chunks.extend(clean_chunks)

    # 3. Si hay complejidad alta o ciclos, recuperar rúbrica de arquitectura y complejidad
    arch_diff = state.get("architecture_diff", {})
    if arch_diff.get("has_cycles") or arch_diff.get("layer_violations"):
        arch_chunks = retriever.retrieve_rubric(
            criterion="architecture_guidelines",
            query="dependencias circulares capas desacoplamiento Clean Hexagonal",
            top_k=2
        )
        rag_chunks.extend(arch_chunks)

    if state.get("complexity_findings"):
        cc_chunks = retriever.retrieve_rubric(
            criterion="cyclomatic_complexity",
            query="umbrales complejidad ciclomática McCabe refactorizar",
            top_k=2
        )
        rag_chunks.extend(cc_chunks)

    return {
        "rag_context": rag_chunks,
        "current_step": "rag_retrieval_completed",
    }
