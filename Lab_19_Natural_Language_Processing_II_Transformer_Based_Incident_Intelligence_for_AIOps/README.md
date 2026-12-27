# Lab 19 - Natural Language Processing II

## Transformer-Based Incident Intelligence for AIOps

### Overview
Built an NLP pipeline for incident intelligence using transformer classification, semantic search, clustering, custom NER and a containerized FastAPI service.

### Tasks Completed

| Task | Work Completed | Result |
|---|---|---|
| 1 | Dataset generation and quality checks | 1,500 tickets |
| 2 | BERT tokenization | Max length 48 |
| 3 | TF-IDF baseline | Test F1: 0.9955 |
| 4 | BERT-Mini classifier | Test F1: 1.000 |
| 5 | MiniLM semantic search | Recall@1: 1.000 |
| 6 | Incident clustering | Normalized ARI: 0.514 |
| 7 | Custom spaCy NER | Test F1: 1.000 |
| 8 | FastAPI and Docker deployment | Healthy container |

### Evaluation Note
Transformer test F1 was 1.000 on the synthetic test split. OOD paraphrase accuracy was 0.300 for the transformer and 0.500 for the TF-IDF baseline. Real-world generalization requires further evaluation.

### Technology Stack
- Python 3.12
- PyTorch
- Hugging Face Transformers
- Sentence Transformers
- spaCy
- scikit-learn
- FastAPI
- Docker

### API Endpoints
- GET /health
- POST /analyze

### Project Structure
- data/ - Incident datasets and knowledge base
- scripts/ - Data preparation, training and evaluation
- models/ - Generated model artifacts
- reports/ - Evaluation results
- service/ - FastAPI application
- evidence/ - Task execution evidence
- Dockerfile - Container configuration

### Docker
Image: ticket-nlp:1.0
Container: ticket-nlp
Memory limit: 2 GB

### Evidence
Task 1 to Task 8 execution evidence is available in the evidence/ directory.

### Notes
Model artifacts are generated locally during the lab workflow. Do not commit virtual environments, credentials, caches or unnecessary generated files.
