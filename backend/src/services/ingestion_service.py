import asyncio
import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import markdown
from backend.src.services.vector_store_service import VectorStoreService
from backend.src.models.query_result import DocumentMetadata
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from backend.src.config.database import get_db_session
import logging

logger = logging.getLogger(__name__)


class IngestionService:
    """Service for ingesting documents and storing them in the vector store"""

    def __init__(self):
        self.vector_store_service = VectorStoreService()

    def calculate_checksum(self, content: str) -> str:
        """Calculate MD5 checksum of content"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def extract_text_from_markdown(self, markdown_content: str) -> str:
        """Extract clean text from markdown content"""
        # Convert markdown to HTML first
        html_content = markdown.markdown(markdown_content)

        # Parse HTML and extract text
        soup = BeautifulSoup(html_content, 'html.parser')
        text = soup.get_text(separator=' ')

        # Clean up the text
        text = ' '.join(text.split())
        return text

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size

            # If this is the last chunk, include the remainder
            if end >= len(text):
                chunks.append(text[start:])
                break

            # Find a good breaking point (space) near the end to avoid cutting words
            while end > start + chunk_size - overlap and end < len(text) and text[end] != ' ':
                end += 1

            # If no space found, force split at chunk_size
            if end == start + chunk_size - overlap and text[end] != ' ':
                end = start + chunk_size

            chunk = text[start:end].strip()
            if chunk:  # Only add non-empty chunks
                chunks.append(chunk)

            # Move start position forward, accounting for overlap
            start = end - overlap if end < len(text) else len(text)

            # If start position is past end of text, break
            if start >= len(text):
                break

        return chunks

    async def process_single_document(self, filepath: str) -> Dict[str, Any]:
        """Process a single document file and store in vector store"""
        try:
            logger.info(f"Processing document: {filepath}")

            # Read the document content
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()

            logger.debug(f"Read document {filepath}, size: {len(content)} bytes")

            # Calculate checksum to check if document has changed
            checksum = self.calculate_checksum(content)

            # Extract clean text from markdown
            clean_text = self.extract_text_from_markdown(content)

            logger.debug(f"Extracted clean text from {filepath}, size: {len(clean_text)} characters")

            # Split into chunks
            chunks = self.chunk_text(clean_text)
            logger.debug(f"Created {len(chunks)} chunks from {filepath}")

            # Store each chunk in vector store
            chunk_ids = []
            for i, chunk in enumerate(chunks):
                logger.debug(f"Storing chunk {i+1}/{len(chunks)} for {filepath}")

                chunk_id = await self.vector_store_service.store_document_chunk(
                    content=chunk,
                    source_document=filepath,
                    metadata={
                        "original_file_size": len(content),
                        "chunk_index": len(chunk_ids),
                        "total_chunks": len(chunks)
                    }
                )
                chunk_ids.append(chunk_id)

            logger.info(f"Processed document {filepath}: {len(chunks)} chunks stored")

            return {
                "filepath": filepath,
                "checksum": checksum,
                "chunks_stored": len(chunk_ids),
                "chunk_ids": chunk_ids
            }

        except FileNotFoundError:
            logger.error(f"Document file not found: {filepath}")
            raise
        except PermissionError:
            logger.error(f"Permission denied accessing document: {filepath}")
            raise
        except Exception as e:
            logger.error(f"Error processing document {filepath}: {str(e)}", exc_info=True)
            raise

    async def ingest_directory(self, directory_path: str, file_pattern: str = "*.md") -> Dict[str, Any]:
        """Ingest all documents in a directory"""
        try:
            logger.info(f"Starting ingestion for directory: {directory_path} with pattern: {file_pattern}")

            directory = Path(directory_path)
            if not directory.exists():
                logger.error(f"Directory does not exist: {directory_path}")
                raise ValueError(f"Directory does not exist: {directory_path}")

            # Find all markdown files
            md_files = list(directory.rglob(file_pattern))
            logger.info(f"Found {len(md_files)} files matching pattern {file_pattern} in {directory_path}")

            results = {
                "processed_files": [],
                "skipped_files": [],  # Files that haven't changed
                "errors": []
            }

            for i, md_file in enumerate(md_files):
                logger.debug(f"Processing file {i+1}/{len(md_files)}: {md_file}")

                try:
                    result = await self.process_single_document(str(md_file))
                    results["processed_files"].append(result)
                    logger.info(f"Successfully processed: {md_file}")
                except Exception as e:
                    error_info = {
                        "filepath": str(md_file),
                        "error": str(e)
                    }
                    results["errors"].append(error_info)
                    logger.error(f"Failed to process {md_file}: {str(e)}", exc_info=True)

            logger.info(f"Ingestion complete: {len(results['processed_files'])} files processed, "
                       f"{len(results['errors'])} errors")

            return results

        except Exception as e:
            logger.error(f"Error ingesting directory {directory_path}: {str(e)}", exc_info=True)
            raise

    async def update_document_if_changed(self, filepath: str, db_session: AsyncSession) -> bool:
        """Update document in vector store if it has changed since last indexing"""
        try:
            # Check if document exists in metadata
            stmt = select(DocumentMetadata).where(DocumentMetadata.filepath == filepath)
            result = await db_session.execute(stmt)
            existing_doc = result.scalar_one_or_none()

            # Read current file content
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read()

            current_checksum = self.calculate_checksum(content)

            # If document exists and hasn't changed, skip
            if existing_doc and existing_doc.checksum == current_checksum:
                logger.info(f"Document unchanged, skipping: {filepath}")
                return False

            # If document exists but has changed, remove old chunks
            if existing_doc:
                deleted_count = await self.vector_store_service.delete_document_chunks(filepath)
                logger.info(f"Removed {deleted_count} old chunks for updated document: {filepath}")

            # Process the document
            result = await self.process_single_document(filepath)

            # Update or create document metadata in database
            if existing_doc:
                existing_doc.checksum = current_checksum
                existing_doc.last_indexed = asyncio.datetime.datetime.utcnow()
                existing_doc.chunk_count = result["chunks_stored"]
            else:
                new_doc = DocumentMetadata(
                    filepath=filepath,
                    title=Path(filepath).stem,
                    checksum=current_checksum,
                    chunk_count=result["chunks_stored"]
                )
                db_session.add(new_doc)

            await db_session.commit()

            logger.info(f"Updated document in vector store: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Error updating document {filepath}: {str(e)}")
            await db_session.rollback()
            raise

    async def ingest_from_docusaurus_docs(self, docs_path: str = "website/docs") -> Dict[str, Any]:
        """Specialized method to ingest from Docusaurus docs directory"""
        return await self.ingest_directory(docs_path, "*.md")

    async def get_docusaurus_docs_structure(self, docs_path: str = "website/docs") -> Dict[str, Any]:
        """Analyze the structure of Docusaurus docs for intelligent ingestion"""
        try:
            import os
            from pathlib import Path

            docs_dir = Path(docs_path)
            if not docs_dir.exists():
                return {"error": f"Docs directory does not exist: {docs_path}"}

            structure = {
                "modules": {},
                "total_files": 0,
                "by_extension": {}
            }

            for root, dirs, files in os.walk(docs_dir):
                rel_root = os.path.relpath(root, docs_dir)

                # Count files by extension
                for file in files:
                    ext = Path(file).suffix
                    structure["by_extension"][ext] = structure["by_extension"].get(ext, 0) + 1
                    structure["total_files"] += 1

                # Group by module directories
                if rel_root != '.':
                    module_files = [f for f in files if f.endswith('.md')]
                    if module_files:
                        structure["modules"][rel_root] = {
                            "path": str(Path(docs_dir) / rel_root),
                            "files": module_files,
                            "count": len(module_files)
                        }

            return structure
        except Exception as e:
            logger.error(f"Error analyzing docs structure: {str(e)}")
            raise

    async def smart_ingest_with_metadata(self, docs_path: str = "website/docs"):
        """Perform intelligent ingestion with metadata extraction from Docusaurus docs"""
        try:
            # Get docs structure
            structure = await self.get_docusaurus_docs_structure(docs_path)

            # Process each module separately
            results = {
                "modules_processed": 0,
                "files_processed": 0,
                "errors": []
            }

            for module_path, module_info in structure.get("modules", {}).items():
                try:
                    module_results = await self.ingest_directory(
                        module_info["path"],
                        "*.md"
                    )

                    results["modules_processed"] += 1
                    results["files_processed"] += len(module_results.get("processed_files", []))
                    results["errors"].extend(module_results.get("errors", []))

                    logger.info(f"Completed ingestion for module: {module_path}")
                except Exception as e:
                    error_msg = f"Error processing module {module_path}: {str(e)}"
                    results["errors"].append({"module": module_path, "error": error_msg})
                    logger.error(error_msg)

            # Also process root docs directory
            try:
                root_results = await self.ingest_directory(docs_path, "*.md")
                results["files_processed"] += len(root_results.get("processed_files", []))
                results["errors"].extend(root_results.get("errors", []))
            except Exception as e:
                error_msg = f"Error processing root docs: {str(e)}"
                results["errors"].append({"module": "root", "error": error_msg})
                logger.error(error_msg)

            return results
        except Exception as e:
            logger.error(f"Error in smart ingestion: {str(e)}")
            raise


# Singleton instance
ingestion_service = IngestionService()