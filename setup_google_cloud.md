# Google Cloud Setup for Multi-Agent System

## Step 1: Create Google Cloud Project

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create a new project** or select an existing one
3. **Note your Project ID** - you'll need this for configuration

## Step 2: Enable Required APIs

Enable these APIs in your Google Cloud project:

```bash
# Using gcloud CLI (recommended)
gcloud services enable aiplatform.googleapis.com
gcloud services enable generativelanguage.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com

# Or enable manually in the console:
# - AI Platform API
# - Generative Language API  
# - Cloud Build API
# - Cloud Run API
```

## Step 3: Set up Authentication

### Option A: Service Account (Recommended for Production)

1. **Create Service Account**:
   - Go to IAM & Admin > Service Accounts
   - Click "Create Service Account"
   - Name: `multi-agent-system`
   - Description: `Service account for enterprise support system`

2. **Assign Roles**:
   - AI Platform User
   - Generative AI User
   - Cloud Run Developer (if deploying)

3. **Create Key**:
   - Click on the service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create new key"
   - Choose JSON format
   - Download the key file

4. **Set Environment Variable**:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
   ```

### Option B: User Account (For Development)

```bash
# Install gcloud CLI if not already installed
# Then authenticate:
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

## Step 4: Update Configuration

Update your `.env` file:

```env
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-actual-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/your/service-account-key.json

# Model Configuration
DEFAULT_MODEL=gemini-2.0-flash-exp
EMBEDDING_MODEL=text-embedding-004

# Remove these if using service account:
# GOOGLE_API_KEY=...
# GOOGLE_GENAI_USE_VERTEXAI=...
```

## Step 5: Test Configuration

Run this test to verify your setup:

```bash
python3 -c "
import google.auth
from google.cloud import aiplatform

try:
    credentials, project = google.auth.default()
    print(f'✅ Authentication successful!')
    print(f'📋 Project: {project}')
    print(f'🔑 Credentials type: {type(credentials).__name__}')
    
    # Test AI Platform
    aiplatform.init(project=project)
    print('✅ AI Platform initialized successfully!')
    
except Exception as e:
    print(f'❌ Configuration error: {e}')
    print('💡 Make sure you have set up authentication correctly')
"
```

## Troubleshooting

### Common Issues:

1. **"Application Default Credentials not found"**
   - Run: `gcloud auth application-default login`
   - Or set `GOOGLE_APPLICATION_CREDENTIALS` environment variable

2. **"Permission denied"**
   - Check that required APIs are enabled
   - Verify service account has correct roles

3. **"Project not found"**
   - Verify project ID is correct
   - Make sure you have access to the project

### Verification Commands:

```bash
# Check current project
gcloud config get-value project

# List enabled APIs
gcloud services list --enabled

# Test authentication
gcloud auth list

# Test AI Platform access
gcloud ai models list --region=us-central1
```
