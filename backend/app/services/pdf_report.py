import io
from datetime import datetime
from typing import Dict, Any, List, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether,
)

CRITERIA_LABELS = {
    "maintainability_index": "Índice de Mantenibilidad",
    "cyclomatic_complexity": "Complejidad Ciclomática",
    "solid_principles": "Principios SOLID",
    "code_duplication": "Duplicación de Código",
    "test_coverage": "Cobertura de Pruebas",
    "architecture": "Directrices de Arquitectura",
    "clean_code": "Estándares Clean Code",
    "dependency_version_control": "Control de Versiones y Dependencias",
    "defect_density": "Métricas DORA / Proceso",
}


class PDFReportGenerator:
    """Generador de Informes de Mejora y Auditoría de Código en formato PDF."""

    def generate(
        self,
        repo_name: str,
        repo_url: str,
        branch: str,
        commit_sha: str,
        global_score: float,
        metrics: List[Dict[str, Any]],
        findings: List[Dict[str, Any]],
        architecture: Dict[str, Any],
        generated_docs: List[Dict[str, Any]],
        dependencies: Optional[Dict[str, Any]] = None,
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        styles = getSampleStyleSheet()

        # Estilos Personalizados
        title_style = ParagraphStyle(
            "DocTitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#1e1b4b"),
        )
        subtitle_style = ParagraphStyle(
            "DocSubTitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#475569"),
        )
        heading_h1 = ParagraphStyle(
            "SectionH1",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor("#312e81"),
            spaceBefore=14,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor("#1e293b"),
        )
        bold_body = ParagraphStyle(
            "BoldBody",
            parent=body_style,
            fontName="Helvetica-Bold",
        )
        code_style = ParagraphStyle(
            "CodeText",
            parent=styles["Normal"],
            fontName="Courier",
            fontSize=7.5,
            leading=10,
            textColor=colors.HexColor("#0f172a"),
        )

        elements = []

        # 1. ENCABEZADO PRINCIPAL
        elements.append(Paragraph("CodeSentinel — Informe de Auditoría y Plan de Mejora", title_style))
        elements.append(Paragraph("Evaluación Continua de Código Multi-lenguaje con Rúbrica RAG y Grafo de Agentes", subtitle_style))
        elements.append(Spacer(1, 10))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#6366f1"), spaceAfter=12))

        # 2. METADATOS DEL REPOSITORIO Y AUDITORÍA
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
        meta_data = [
            [
                Paragraph("<b>Repositorio:</b>", body_style),
                Paragraph(f"{repo_name} ({repo_url})", body_style),
                Paragraph("<b>Fecha Auditoría:</b>", body_style),
                Paragraph(now_str, body_style),
            ],
            [
                Paragraph("<b>Rama Analizada:</b>", body_style),
                Paragraph(branch or "main", body_style),
                Paragraph("<b>Commit SHA:</b>", body_style),
                Paragraph(commit_sha[:10] if commit_sha else "HEAD", code_style),
            ],
        ]
        meta_table = Table(meta_data, colWidths=[90, 200, 100, 150])
        meta_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 12))

        # 3. SCORE GLOBAL Y RESUMEN EJECUTIVO
        score_val = global_score if global_score is not None else 0.0
        if score_val >= 80:
            score_status = "SALUDABLE / EXCELENTE"
            status_color = colors.HexColor("#10b981")
            score_bg = colors.HexColor("#ecfdf5")
        elif score_val >= 60:
            score_status = "MODERADO / REQUIERE ATENCIÓN"
            status_color = colors.HexColor("#f59e0b")
            score_bg = colors.HexColor("#fffbeb")
        else:
            score_status = "CRÍTICO / DEUDA TÉCNICA ELEVADA"
            status_color = colors.HexColor("#f43f5e")
            score_bg = colors.HexColor("#fff1f2")

        score_box_data = [
            [
                Paragraph(f"<font size='26' color='{status_color.hexval()}'><b>{score_val:.1f}</b></font><br/><font size='8' color='#64748b'>/ 100 PUNTOS</font>", ParagraphStyle("ScoreVal", alignment=1)),
                Paragraph(
                    f"<b>Diagnóstico Ejecutivo:</b> El repositorio ha obtenido una calificación de <b>{score_val:.1f}/100</b> ({score_status}).<br/>"
                    f"Se detectaron un total de <b>{len(findings)} hallazgos</b> cualitativos y estructurales. "
                    f"A continuación se presenta el desglose por los 8 criterios de calidad y el plan de acción priorizado.",
                    body_style,
                ),
            ]
        ]
        score_table = Table(score_box_data, colWidths=[130, 410])
        score_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), score_bg),
            ("BOX", (0, 0), (-1, -1), 1.5, status_color),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(score_table)
        elements.append(Spacer(1, 14))

        # 4. TABLA DE LOS 8 CRITERIOS DE CALIDAD
        elements.append(Paragraph("1. Desglose de los 8 Criterios de Calidad", heading_h1))
        
        metrics_rows = [
            [
                Paragraph("<b>Criterio de Evaluación</b>", bold_body),
                Paragraph("<b>Puntaje</b>", bold_body),
                Paragraph("<b>Umbral Objetivo</b>", bold_body),
                Paragraph("<b>Estado</b>", bold_body),
            ]
        ]

        metrics_map = {m.get("criterio"): m.get("valor", 0.0) for m in metrics}
        for crit_key, label in CRITERIA_LABELS.items():
            val = metrics_map.get(crit_key, 75.0)
            if val >= 70:
                stat_text = "<font color='#10b981'><b>Aceptable</b></font>"
            elif val >= 50:
                stat_text = "<font color='#f59e0b'><b>Atención</b></font>"
            else:
                stat_text = "<font color='#f43f5e'><b>Crítico</b></font>"

            target_val = "≥ 65" if "maint" in crit_key else "≥ 70" if "cov" in crit_key else "0 violaciones"
            metrics_rows.append([
                Paragraph(label, body_style),
                Paragraph(f"{val:.1f} / 100", bold_body),
                Paragraph(target_val, body_style),
                Paragraph(stat_text, body_style),
            ])

        metrics_table = Table(metrics_rows, colWidths=[200, 110, 110, 120])
        metrics_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("PADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(metrics_table)
        elements.append(Spacer(1, 14))

        # 5. DIAGNÓSTICO DE ARQUITECTURA
        elements.append(Paragraph("2. Diagnóstico de Arquitectura y Modularidad", heading_h1))
        has_cycles = architecture.get("has_circular_dependencies") or len(architecture.get("ciclos_detectados", [])) > 0
        cycles = architecture.get("ciclos_detectados", [])

        if has_cycles:
            arch_summary = (
                f"<font color='#f43f5e'><b>⚠️ ALERTA CRÍTICA: Se detectaron {len(cycles)} dependencias circulares.</b></font><br/>"
                f"Bucles detectados:<br/>" +
                "<br/>".join([f"• <code>{' → '.join(c)}</code>" for c in cycles])
            )
        else:
            arch_summary = "<font color='#10b981'><b>✓ Grafo Acíclico (DAG):</b> No se encontraron dependencias circulares ni violaciones de capas directas.</font>"

        arch_table = Table([[Paragraph(arch_summary, body_style)]], colWidths=[540])
        arch_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff1f2") if has_cycles else colors.HexColor("#f0fdf4")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#f43f5e") if has_cycles else colors.HexColor("#10b981")),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        elements.append(arch_table)
        elements.append(Spacer(1, 14))

        # 6. PLAN DE MEJORA Y HALLAZGOS PRIORIZADOS
        elements.append(Paragraph("3. Plan de Mejora y Acciones Priorizadas", heading_h1))
        
        if not findings:
            elements.append(Paragraph("No se encontraron violaciones críticas en el código analizado.", body_style))
        else:
            crit_findings = [f for f in findings if f.get("severidad") in ("critical", "high")]
            other_findings = [f for f in findings if f.get("severidad") not in ("critical", "high")]
            ordered_findings = crit_findings + other_findings

            for idx, f in enumerate(ordered_findings[:15], 1):
                sev = f.get("severidad", "info").upper()
                sev_color = "#f43f5e" if sev in ("CRITICAL", "HIGH") else "#f59e0b"
                
                file_line = f"{f.get('file_path', '')}" + (f":L{f.get('line_number')}" if f.get('line_number') else "")
                fn_name = f" | Función: <code>{f.get('function_name')}</code>" if f.get('function_name') else ""
                rag_source = f" (Rúbrica RAG: {f.get('rag_source')})" if f.get('rag_source') else ""

                finding_content = [
                    [
                        Paragraph(f"<b>#{idx}. [{sev}] {f.get('criterio', '').replace('_', ' ').upper()}</b> — <code>{file_line}</code>{fn_name}", ParagraphStyle("FindingH", fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.HexColor(sev_color))),
                    ],
                    [
                        Paragraph(f"<b>Problema:</b> {f.get('explicacion', '')}{rag_source}", body_style),
                    ],
                    [
                        Paragraph(f"<b>Acción Recomendada:</b> {f.get('sugerencia', 'Refactorizar de acuerdo al estándar')}", ParagraphStyle("Sugg", fontName="Helvetica", fontSize=8, textColor=colors.HexColor("#065f46"))),
                    ],
                ]
                f_table = Table(finding_content, colWidths=[540])
                f_table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
                    ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#ffffff")),
                    ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#f0fdf4")),
                    ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#cbd5e1")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#f1f5f9")),
                    ("PADDING", (0, 0), (-1, -1), 4),
                ]))
                elements.append(KeepTogether([f_table, Spacer(1, 6)]))

        # 7. AUDITORÍA DE DEPENDENCIAS Y PLAN DE ACTUALIZACIONES
        if dependencies and dependencies.get("dependencies"):
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("4. Auditoría de Dependencias y Plan de Actualizaciones", heading_h1))
            
            tot_d = dependencies.get("total_dependencies", 0)
            up_d = dependencies.get("up_to_date_count", 0)
            out_d = dependencies.get("outdated_count", 0)
            incomp_d = dependencies.get("incompatible_count", 0)
            d_score = dependencies.get("score", 100.0)

            dep_summary_text = (
                f"<b>Resumen de Ecosistema:</b> Total dependencias analizadas: <b>{tot_d}</b> | "
                f"<font color='#10b981'><b>Al día: {up_d}</b></font> | "
                f"<font color='#f59e0b'><b>Desactualizadas: {out_d}</b></font> | "
                f"<font color='#f43f5e'><b>Incompatibles / Críticas: {incomp_d}</b></font> "
                f"(Índice de Salud: <b>{d_score:.1f}/100</b>)"
            )
            dep_sum_table = Table([[Paragraph(dep_summary_text, body_style)]], colWidths=[540])
            dep_sum_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))
            elements.append(dep_sum_table)
            elements.append(Spacer(1, 8))

            dep_rows = [
                [
                    Paragraph("<b>Paquete / Origen</b>", bold_body),
                    Paragraph("<b>Versión Actual</b>", bold_body),
                    Paragraph("<b>Versión Propuesta</b>", bold_body),
                    Paragraph("<b>Estado</b>", bold_body),
                    Paragraph("<b>Comando de Actualización Sugerido</b>", bold_body),
                ]
            ]

            for d_item in dependencies.get("dependencies", [])[:20]:
                st = d_item.get("status", "up_to_date")
                if st == "incompatible":
                    st_label = "<font color='#f43f5e'><b>Incompatible</b></font>"
                elif st == "major_update":
                    st_label = "<font color='#e11d48'><b>Major Update</b></font>"
                elif st == "minor_update":
                    st_label = "<font color='#d97706'><b>Minor Update</b></font>"
                elif st == "patch_update":
                    st_label = "<font color='#0284c7'><b>Patch</b></font>"
                else:
                    st_label = "<font color='#10b981'><b>Al día</b></font>"

                src_name = f"{d_item.get('package_name', '')}<br/><font size='6.5' color='#64748b'>({d_item.get('source_file', 'manifiesto')})</font>"
                cmd_txt = d_item.get("upgrade_command") or "—"

                dep_rows.append([
                    Paragraph(src_name, body_style),
                    Paragraph(f"<code>{d_item.get('current_version', 'N/A')}</code>", body_style),
                    Paragraph(f"<code>{d_item.get('recommended_version', 'N/A')}</code>", bold_body),
                    Paragraph(st_label, body_style),
                    Paragraph(f"<code>{cmd_txt}</code>", code_style),
                ])

            dep_table = Table(dep_rows, colWidths=[130, 85, 95, 80, 150])
            dep_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("PADDING", (0, 0), (-1, -1), 4),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            elements.append(KeepTogether([dep_table]))

        # 8. DOCUMENTACIÓN ADR GENERADA
        if generated_docs:
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("5. Architecture Decision Records (ADRs) Autogenerados", heading_h1))
            for doc_item in generated_docs:
                elements.append(Paragraph(f"• <b>{doc_item.get('titulo', 'ADR')}</b> (Ruta: <code>{doc_item.get('path', '')}</code>)", body_style))

        # Compilar documento
        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
