# Quickstart Guide: Docusaurus Book Builder for Physical AI & Humanoid Robotics

## Prerequisites

- Node.js 18+ (for Docusaurus frontend)
- Python 3.11+ (for backend services)
- Git
- A GitHub account for deployment
- An OpenAI API key for the RAG functionality
- Access to Neon Postgres and Qdrant services

## Setup Instructions

### 1. Clone and Initialize the Repository
```bash
git clone https://github.com/your-org/physical-ai-humanoid-robotics-book.git
cd physical-ai-humanoid-robotics-book
```

### 2. Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and database URLs
   ```

4. Run the backend server:
   ```bash
   uvicorn src.main:app --reload
   ```

### 3. Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd ../frontend  # from repository root
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Configure Docusaurus:
   ```bash
   # Edit docusaurus.config.js with your site details
   # Set up the API endpoint for backend services
   ```

4. Run the development server:
   ```bash
   npm run start
   ```

### 4. Database Setup
1. Create a free Neon Postgres database
2. Set up the required tables using the schema from data-model.md
3. Set up Qdrant for vector storage of embeddings

### 5. Content Creation Workflow
1. Add your book content to the `/docs` directory in the frontend
2. Organize content in modules, chapters, and lessons
3. Follow the writing style guidelines (technical + beginner friendly)
4. Include ROS 2 examples, Gazebo/Isaac workflows as MDX components

### 6. RAG System Setup
1. Generate embeddings for your content:
   ```bash
   cd backend
   python -m src.embedding_generator
   ```
2. The system will process your MDX content and store embeddings in Qdrant

### 7. Deployment to GitHub Pages
1. Set up the repository with GitHub Pages enabled
2. Configure the GitHub Actions workflow for deployment:
   ```yaml
   # .github/workflows/deploy.yml
   # Example workflow provided in the repo
   ```
3. Push changes to trigger deployment

## Running the Application

### Development
- Run backend: `cd backend && uvicorn src.main:app --reload`
- Run frontend: `cd frontend && npm run start`

### Production
- Build frontend: `cd frontend && npm run build`
- The backend can be deployed to any cloud provider that supports Python/ASGI

## Key Configuration Points

1. **API Endpoint Configuration**: Ensure the frontend is configured to call the correct backend API endpoint
2. **OpenAI API Key**: Required for the RAG functionality
3. **Database URLs**: Neon Postgres and Qdrant endpoints
4. **Authentication**: OAuth 2.0 setup for user accounts

## Testing

1. Run backend tests: `cd backend && pytest`
2. Run frontend tests: `cd frontend && npm test`
3. End-to-end tests: `npx playwright test`

## Adding New Content

1. Create new MDX files in the appropriate module directory in `/docs`
2. Update `sidebars.js` to include the new content in the navigation
3. Ensure all new content adheres to the academic clarity and technical precision requirements
4. Rebuild the site to include the new content

## Validation Steps

After setup, run through these validation steps to ensure everything is working:

1. **Backend API Test:**
   - Start the backend: `cd backend && uvicorn src.main:app --reload`
   - Visit `http://localhost:8000/docs` to verify the API documentation loads
   - Test the health endpoint: `curl http://localhost:8000/health`

2. **Frontend Test:**
   - Start the frontend: `cd frontend && npm run start`
   - Visit `http://localhost:3000` to verify the book loads
   - Navigate through different chapters/modules to ensure proper routing

3. **Database Connection:**
   - Verify the Neon Postgres connection by attempting to create/get a user via API
   - Confirm Qdrant is connected for vector storage

4. **RAG Functionality:**
   - Test the RAG chatbot endpoint with a sample query
   - Verify it returns content-based answers and source references

5. **Authentication:**
   - Test user registration and login endpoints
   - Verify protected endpoints require authentication

6. **Content Management:**
   - If you're an instructor/author, try creating and updating content
   - Verify the publishing workflow works properly