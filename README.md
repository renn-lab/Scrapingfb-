# Facebook Reels Winning Pattern Detector - Backend

This project is a FastAPI backend for collecting winning patterns from Facebook Reels using AgentBay (Browser Use) and generating AI templates using OpenAI.

## Features
- **Reels Collection**: Collects top performing reels from Facebook Search and Related/Suggested modules.
- **AI Templates**: Generates hooks, titles, and captions based on collected data.
- **Background Tasks**: Efficient async processing.
- **Caching**: 24h caching for same keyword/locale.
- **Global Support**: Configurable language and country.

## Prerequisites
- Docker & Docker Compose
- Supabase Account (Postgres Limitless/Pro/Free)
- AgentBay Account & API Key
- OpenAI API Key

## Setup

1. **Clone the repository**
2. **Create a `.env` file** in the root directory:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@host:port/dbname
   AGENTBAY_API_KEY=your_agentbay_key
   OPENAI_API_KEY=your_openai_key
   OPENAI_MODEL=gpt-3.5-turbo
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```
   The API will be available at `http://localhost:8000`.

## API Usage

### Collect Reels
```bash
curl -X POST "http://localhost:8000/api/collect/reels" \
     -H "Content-Type: application/json" \
     -d '{
           "keyword": "ai automation",
           "language": "en",
           "country": "US"
         }'
```
Response:
```json
{
  "job_id": "uuid...",
  "status": "queued",
  "cached": false
}
```

### Check Status
```bash
curl "http://localhost:8000/api/collect/status/{job_id}"
```

## Deployment (EasyPanel)
1. Push this repository to GitHub/GitLab.
2. In EasyPanel, create a new Service > App.
3. Select your repository.
4. Set the Build Type to Dockerfile.
5. In Environment Variables, add your `DATABASE_URL`, `AGENTBAY_API_KEY`, etc.
6. Deploy.

## Project Structure
- `app/api`: API endpoints
- `app/services`: Business logic (AgentBay, AI, Collector)
- `app/db`: Database models and session
- `app/utils`: Utilities like metric parsing

## License
Proprietary
