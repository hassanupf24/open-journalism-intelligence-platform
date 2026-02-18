# Document Whisperer Agent

**OCR and summarize leaked documents with provenance preservation.**

## Features
- Open-source OCR (Tesseract)
- Layout analysis
- Entity extraction from documents
- Metadata stripping for source protection
- Provenance chain tracking

## Usage
```python
from agents.document_whisperer import DocumentWhispererAgent

agent = DocumentWhispererAgent()
result = await agent.process_document("leaked_doc.pdf")
print(result.summary)
print(result.entities)
```
