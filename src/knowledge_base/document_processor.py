"""Document processing utilities for knowledge base creation."""

import os
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional
from docx import Document
import json
from src.utils.logging_config import logger
from src.config import settings


class DocumentProcessor:
    """Processes various document formats for knowledge base creation."""
    
    def __init__(self):
        self.dataset_path = Path(settings.dataset_path)
        self.knowledge_base_path = Path(settings.knowledge_base_path)
        self.knowledge_base_path.mkdir(exist_ok=True)
    
    def process_docx_manual(self, file_path: Path) -> List[Dict[str, Any]]:
        """Process a DOCX manual file and extract structured content."""
        logger.info(f"Processing DOCX file: {file_path}")
        
        try:
            doc = Document(file_path)
            sections = []
            current_section = {"title": "", "content": "", "type": "manual"}
            
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if not text:
                    continue
                
                # Detect headings (simple heuristic based on style or formatting)
                if paragraph.style.name.startswith('Heading') or len(text) < 100 and text.isupper():
                    if current_section["content"]:
                        sections.append(current_section.copy())
                    current_section = {
                        "title": text,
                        "content": "",
                        "type": "manual",
                        "source": file_path.name
                    }
                else:
                    current_section["content"] += text + "\n"
            
            # Add the last section
            if current_section["content"]:
                sections.append(current_section)
            
            logger.info(f"Extracted {len(sections)} sections from {file_path.name}")
            return sections
            
        except Exception as e:
            logger.error(f"Error processing DOCX file {file_path}: {e}")
            return []
    
    def process_csv_tickets(self, file_path: Path) -> List[Dict[str, Any]]:
        """Process CSV ticket data for training examples."""
        logger.info(f"Processing CSV file: {file_path}")
        
        try:
            df = pd.read_csv(file_path)
            tickets = []
            
            for _, row in df.iterrows():
                ticket = {
                    "subject": row.get("subject", ""),
                    "body": row.get("body", ""),
                    "answer": row.get("answer", ""),
                    "type": row.get("type", ""),
                    "queue": row.get("queue", ""),
                    "priority": row.get("priority", ""),
                    "language": row.get("language", "en"),
                    "tags": [row.get(f"tag_{i}", "") for i in range(1, 9) if row.get(f"tag_{i}", "")],
                    "source": file_path.name
                }
                tickets.append(ticket)
            
            logger.info(f"Processed {len(tickets)} tickets from {file_path.name}")
            return tickets
            
        except Exception as e:
            logger.error(f"Error processing CSV file {file_path}: {e}")
            return []
    
    def process_all_documents(self) -> Dict[str, List[Dict[str, Any]]]:
        """Process all documents in the dataset directory."""
        logger.info("Starting document processing...")
        
        processed_data = {
            "manuals": [],
            "tickets": []
        }
        
        # Process DOCX manuals
        for docx_file in self.dataset_path.glob("*.docx"):
            sections = self.process_docx_manual(docx_file)
            processed_data["manuals"].extend(sections)
        
        # Process CSV tickets
        for csv_file in self.dataset_path.glob("*.csv"):
            tickets = self.process_csv_tickets(csv_file)
            processed_data["tickets"].extend(tickets)
        
        # Save processed data
        output_file = self.knowledge_base_path / "processed_documents.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(processed_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Processed {len(processed_data['manuals'])} manual sections and {len(processed_data['tickets'])} tickets")
        logger.info(f"Saved processed data to {output_file}")
        
        return processed_data
