# Multi-Agent Enterprise Support System

A sophisticated multi-agent system built with Google's Agent Development Kit (ADK) for enterprise employee issue resolution. The system features empathetic communication, intelligent knowledge retrieval, automatic escalation, and self-evolving communication protocols.

## 🌟 Features

### Core Agents
- **Communication Agent**: Empathetic user-facing agent that handles initial interactions with emotional intelligence
- **Retrieval Agent**: Intelligent knowledge base search using vector embeddings and semantic similarity
- **Escalation Agent**: Automated escalation system that identifies critical issues and notifies human agents
- **Critic Agent**: Monitoring system that evaluates agent interactions and provides feedback for improvement

### Advanced Capabilities
- **Self-Evolving Protocols**: Agents develop their own communication patterns and "language" through training
- **Emotional Intelligence**: Detects user emotions and adapts responses accordingly
- **Multi-language Support**: Handles tickets in multiple languages (English, German, etc.)
- **Knowledge Base Integration**: Processes HR, IT, and Payroll manuals for intelligent responses
- **Performance Monitoring**: Comprehensive evaluation and learning system

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Enterprise Support System                │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────────┐                │
│  │ Communication   │    │ Retrieval       │                │
│  │ Agent           │◄──►│ Agent           │                │
│  │ (Empathetic)    │    │ (Knowledge)     │                │
│  └─────────────────┘    └─────────────────┘                │
│           │                       │                        │
│           ▼                       ▼                        │
│  ┌─────────────────┐    ┌─────────────────┐                │
│  │ Escalation      │    │ Critic          │                │
│  │ Agent           │    │ Agent           │                │
│  │ (Email/Alert)   │    │ (Monitor)       │                │
│  └─────────────────┘    └─────────────────┘                │
├─────────────────────────────────────────────────────────────┤
│                    Orchestrator                             │
│              (Workflow Management)                          │
├─────────────────────────────────────────────────────────────┤
│  Knowledge Base     │  Protocol Engine  │  Vector Store    │
│  (Manuals/Tickets)  │  (Self-Learning)  │  (Semantic)      │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Cloud Project (for ADK)
- SMTP server access (for escalation emails)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ecgadk
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
Create a `.env` file:
```env
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json

# Email Configuration (for escalation)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@company.com
EMAIL_PASSWORD=your-app-password
ESCALATION_EMAIL=support-team@company.com

# Model Configuration
DEFAULT_MODEL=gemini-2.0-flash
EMBEDDING_MODEL=text-embedding-004

# System Configuration
LOG_LEVEL=INFO
ENABLE_CUSTOM_PROTOCOL=true
PROTOCOL_LEARNING_RATE=0.1
```

4. **Prepare your dataset**
Place your documents in the `dataset/` folder:
- HR manuals (`.docx`)
- IT support manuals (`.docx`)
- Payroll manuals (`.docx`)
- Historical tickets (`.csv`)

### Running the System

#### Interactive Mode (Testing)
```bash
python main.py --mode interactive
```

#### Training Mode (Protocol Development)
```bash
python main.py --mode training --training-sessions 200
```

#### Evaluation Mode (Performance Testing)
```bash
python main.py --mode evaluation
```

## 📊 Usage Examples

### Basic Support Interaction
```
🤖 Enterprise Support: How can I help you today?
User: My computer crashed and I lost all my work!

⏳ Processing your request...

✅ Response:
I understand how frustrating this must be, especially when you've lost important work. 
Let me help you right away.

Based on our knowledge base, here's what I found:
**1. From IT Support Manual - Computer Crash Recovery** (Relevance: 0.92)
For computer crashes with data loss, try these immediate steps:
1. Don't restart the computer immediately
2. Check if auto-save features were enabled
3. Look for temporary files in the recovery folder...

📊 Interaction Score: 8.5/10
```

### Critical Issue Escalation
```
User: I think there's been a security breach in our system!

✅ Response:
I understand this is a serious security concern that requires immediate attention.

🚨 This issue has been escalated to human support.

This issue has been escalated to our human support team due to: Critical keyword detected: security breach. 
You should receive a response from a human agent within 1 hour.

📊 Interaction Score: 9.2/10
```

## 🧠 Communication Protocol Development

The system develops its own communication protocols through:

### 1. Pattern Recognition
- Tracks successful agent interaction sequences
- Identifies optimal workflows for different issue types
- Learns from high-scoring interactions

### 2. Protocol Evolution
- Automatically creates variations of successful protocols
- Deprecates low-performing patterns
- Adapts to new types of issues over time

### 3. Agent Vocabulary Development
- Builds domain-specific vocabularies for each agent
- Develops shorthand communication between agents
- Creates efficient information transfer patterns

### Example Protocol Evolution
```
Initial Protocol: CommunicationAgent -> RetrievalAgent -> EscalationAgent -> CriticAgent
Evolved Protocol: CommunicationAgent -> RetrievalAgent -> CriticAgent (for low-urgency IT issues)
Advanced Protocol: CommunicationAgent -> EscalationAgent (for critical security issues)
```

## 🔧 Configuration

### Agent Behavior Customization
Each agent can be customized through configuration:

```python
# Communication Agent
EMPATHY_LEVEL = "high"  # low, medium, high
RESPONSE_STYLE = "professional"  # casual, professional, formal

# Escalation Agent
ESCALATION_THRESHOLD = 7.0  # Score threshold for escalation
CRITICAL_KEYWORDS = ["breach", "down", "emergency"]

# Critic Agent
EVALUATION_CRITERIA = ["empathy", "accuracy", "efficiency"]
LEARNING_RATE = 0.1
```

### Knowledge Base Configuration
```python
# Vector Store Settings
EMBEDDING_MODEL = "text-embedding-004"
SIMILARITY_THRESHOLD = 0.7
MAX_RESULTS = 5

# Document Processing
SUPPORTED_FORMATS = [".docx", ".csv", ".xlsx"]
CHUNK_SIZE = 500  # Characters per chunk
OVERLAP = 50  # Character overlap between chunks
```

## 📈 Monitoring and Analytics

### Performance Metrics
- **Interaction Scores**: Average quality rating (1-10)
- **Escalation Rate**: Percentage of issues escalated
- **Resolution Rate**: Issues resolved without escalation
- **Protocol Efficiency**: Communication pattern effectiveness
- **User Satisfaction**: Derived from interaction patterns

### Protocol Analytics
- **Protocol Usage**: Frequency of different agent sequences
- **Success Rates**: Performance by protocol type
- **Evolution Tracking**: How protocols change over time
- **Vocabulary Growth**: Agent communication development

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Run Integration Tests
```bash
pytest tests/test_integration.py -v
```

### Performance Benchmarking
```bash
python -m pytest tests/test_performance.py --benchmark-only
```

## 🚀 Deployment

### Local Development
```bash
python main.py --mode interactive
```

### Docker Deployment
```bash
docker build -t enterprise-support .
docker run -p 8000:8000 enterprise-support
```

### Cloud Deployment (Google Cloud Run)
```bash
gcloud run deploy enterprise-support \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Agent Development Kit (ADK) team
- Sentence Transformers library
- FAISS for efficient similarity search
- The open-source community

## 📞 Support

For questions and support:
- Create an issue in this repository
- Contact the development team
- Check the documentation wiki

---

**Built with ❤️ using Google ADK and modern AI technologies**
