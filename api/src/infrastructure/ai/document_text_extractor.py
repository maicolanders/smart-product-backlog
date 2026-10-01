import asyncio
import io
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from docx import Document as DocxDocument
from docx.opc.exceptions import PackageNotFoundError

from src.domain.exceptions import ExternalServiceException
from src.domain.services.text_extraction import TextExtractionServiceInterface


class DocumentTextExtractor(TextExtractionServiceInterface):
    """Extrae texto plano de PDF, DOCX, XLSX/XLS y TXT sin depender de
    ningún servicio externo (todo corre localmente en el proceso)."""

    async def extract(self, file_name: str, content: bytes) -> str:
        extension = Path(file_name).suffix.lower()
        try:
            if extension == ".pdf":
                return await asyncio.to_thread(self._extract_pdf, content)
            if extension == ".docx":
                return await asyncio.to_thread(self._extract_docx, content)
            if extension in (".xlsx", ".xls"):
                return await asyncio.to_thread(self._extract_xlsx, content)
            return self._extract_plain_text(content)
        except (PdfReadError, PackageNotFoundError, ValueError, KeyError) as exc:
            raise ExternalServiceException(
                f"No se pudo leer el archivo '{file_name}': el formato parece "
                "estar dañado o no corresponde a su extensión."
            ) from exc

    @staticmethod
    def _extract_pdf(content: bytes) -> str:
        reader = PdfReader(io.BytesIO(content))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(p.strip() for p in pages if p.strip())

    @staticmethod
    def _extract_docx(content: bytes) -> str:
        document = DocxDocument(io.BytesIO(content))
        paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        tables_text = [
            " | ".join(cell.text.strip() for cell in row.cells)
            for table in document.tables
            for row in table.rows
        ]
        return "\n".join(paragraphs + tables_text)

    @staticmethod
    def _extract_xlsx(content: bytes) -> str:
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        lines: list[str] = []
        for sheet in workbook.worksheets:
            lines.append(f"[Hoja: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                values = [str(cell) for cell in row if cell is not None]
                if values:
                    lines.append(" | ".join(values))
        return "\n".join(lines)

    @staticmethod
    def _extract_plain_text(content: bytes) -> str:
        return content.decode("utf-8", errors="replace").strip()
