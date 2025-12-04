"""
Knowledge Base - RAG System for Caseworker Guidance
Handles ingestion, embedding, and retrieval of policy documents
"""
import os
from typing import List, Dict, Optional
from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import fitz  # PyMuPDF
import re


class KnowledgeBase:
    """RAG system for visa policy documents and caseworker guidance"""
    
    def __init__(self, data_dir: str = "app/ai/data"):
        """Initialize knowledge base with vector store"""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(self.data_dir / "vectordb"),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Create collections
        self.guidance_collection = self.client.get_or_create_collection(
            name="caseworker_guidance",
            metadata={"description": "UK visa caseworker guidance documents"}
        )
        
        self.rejection_collection = self.client.get_or_create_collection(
            name="rejection_patterns",
            metadata={"description": "Patterns from visa rejection letters"}
        )
    
    def ingest_caseworker_guidance(self, pdf_path: str, document_name: str) -> Dict:
        """
        Ingest caseworker guidance PDF into knowledge base
        Chunks document and creates embeddings
        """
        print(f"Ingesting caseworker guidance: {document_name}")
        
        # Extract text from PDF
        text_chunks = self._extract_and_chunk_pdf(pdf_path)
        
        # Create embeddings and store
        chunk_ids = []
        for idx, chunk in enumerate(text_chunks):
            chunk_id = f"{document_name}_chunk_{idx}"
            embedding = self.embedding_model.encode(chunk["text"]).tolist()
            
            self.guidance_collection.add(
                ids=[chunk_id],
                embeddings=[embedding],
                documents=[chunk["text"]],
                metadatas=[{
                    "source": document_name,
                    "page": chunk["page"],
                    "chunk_index": idx,
                    "type": "caseworker_guidance"
                }]
            )
            chunk_ids.append(chunk_id)
        
        return {
            "document": document_name,
            "chunks_ingested": len(chunk_ids),
            "status": "success"
        }
    
    def ingest_rejection_letter(self, pdf_path: str, letter_id: str, 
                                rejection_reason: Optional[str] = None) -> Dict:
        """
        Ingest rejection letter and extract patterns
        """
        print(f"Ingesting rejection letter: {letter_id}")
        
        # Extract text
        text_chunks = self._extract_and_chunk_pdf(pdf_path, chunk_size=500)
        
        # Extract rejection patterns
        patterns = self._extract_rejection_patterns(text_chunks)
        
        # Store patterns with embeddings
        for idx, pattern in enumerate(patterns):
            pattern_id = f"{letter_id}_pattern_{idx}"
            embedding = self.embedding_model.encode(pattern["text"]).tolist()
            
            self.rejection_collection.add(
                ids=[pattern_id],
                embeddings=[embedding],
                documents=[pattern["text"]],
                metadatas=[{
                    "source": letter_id,
                    "reason": rejection_reason or "unspecified",
                    "pattern_type": pattern["type"],
                    "keywords": ",".join(pattern["keywords"])
                }]
            )
        
        return {
            "letter_id": letter_id,
            "patterns_extracted": len(patterns),
            "status": "success"
        }
    
    def query_guidance(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Query caseworker guidance for relevant policies
        """
        query_embedding = self.embedding_model.encode(query).tolist()
        
        results = self.guidance_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        formatted_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "relevance_score": 1 - results["distances"][0][i] if results["distances"] else 0
                })
        
        return formatted_results
    
    def query_rejection_patterns(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Query rejection patterns similar to applicant's situation
        """
        query_embedding = self.embedding_model.encode(query).tolist()
        
        results = self.rejection_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        formatted_results = []
        if results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "text": doc,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "similarity_score": 1 - results["distances"][0][i] if results["distances"] else 0
                })
        
        return formatted_results
    
    def get_relevant_context(self, application_summary: str) -> Dict:
        """
        Get comprehensive context for application evaluation
        Combines guidance and rejection patterns
        """
        # Query guidance
        guidance = self.query_guidance(application_summary, n_results=3)
        
        # Query rejection patterns
        patterns = self.query_rejection_patterns(application_summary, n_results=3)
        
        return {
            "relevant_guidance": guidance,
            "similar_rejection_patterns": patterns,
            "context_quality": self._assess_context_quality(guidance, patterns)
        }
    
    def _extract_and_chunk_pdf(self, pdf_path: str, chunk_size: int = 1000) -> List[Dict]:
        """
        Extract text from PDF and split into chunks
        """
        chunks = []
        
        with fitz.open(pdf_path) as doc:
            for page_num, page in enumerate(doc):
                text = page.get_text()
                
                # Split text into chunks
                words = text.split()
                current_chunk = []
                
                for word in words:
                    current_chunk.append(word)
                    if len(' '.join(current_chunk)) >= chunk_size:
                        chunks.append({
                            "text": ' '.join(current_chunk),
                            "page": page_num + 1
                        })
                        current_chunk = []
                
                # Add remaining words
                if current_chunk:
                    chunks.append({
                        "text": ' '.join(current_chunk),
                        "page": page_num + 1
                    })
        
        return chunks
    
    def _extract_rejection_patterns(self, text_chunks: List[Dict]) -> List[Dict]:
        """
        Extract common rejection patterns from rejection letters
        """
        patterns = []
        
        # Common rejection indicators
        rejection_keywords = [
            "insufficient funds", "inadequate documentation", "not satisfied",
            "fail to demonstrate", "unable to verify", "inconsistent",
            "lack of evidence", "questionable", "doubtful", "overstay risk"
        ]
        
        for chunk in text_chunks:
            text = chunk["text"].lower()
            
            # Check for rejection keywords
            found_keywords = [kw for kw in rejection_keywords if kw in text]
            
            if found_keywords:
                patterns.append({
                    "text": chunk["text"],
                    "type": "rejection_reason",
                    "keywords": found_keywords,
                    "page": chunk["page"]
                })
        
        return patterns
    
    def _assess_context_quality(self, guidance: List[Dict], 
                                patterns: List[Dict]) -> str:
        """
        Assess quality of retrieved context
        """
        guidance_score = sum(g.get("relevance_score", 0) for g in guidance)
        pattern_score = sum(p.get("similarity_score", 0) for p in patterns)
        
        avg_score = (guidance_score + pattern_score) / (len(guidance) + len(patterns))
        
        if avg_score > 0.7:
            return "HIGH"
        elif avg_score > 0.5:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        guidance_count = self.guidance_collection.count()
        rejection_count = self.rejection_collection.count()
        
        return {
            "caseworker_guidance_chunks": guidance_count,
            "rejection_patterns": rejection_count,
            "total_documents": guidance_count + rejection_count,
            "status": "ready" if guidance_count > 0 else "needs_data"
        }


# Singleton instance
knowledge_base = KnowledgeBase()
