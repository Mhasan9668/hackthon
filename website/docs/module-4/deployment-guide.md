---
title: Deployment Guide
sidebar_label: Deployment Guide
sidebar_position: 3
description: Complete guide for deploying the RAG system with Docusaurus documentation
---

# Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying the RAG system alongside your Docusaurus documentation site. The deployment involves both backend services and frontend integration.

## Prerequisites

Before deploying, ensure you have:

- Access to a server or cloud platform for the backend API
- Qdrant Cloud account (free tier available)
- Neon Serverless Postgres account (free tier available)
- OpenAI API key
- GitHub Pages access for frontend deployment (if using GitHub Pages)

## Backend Deployment

### Environment Variables

Create a `.env` file with the following variables:

```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Qdrant Configuration
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
QDRANT_COLLECTION_NAME=book_content

# Database Configuration
DATABASE_URL=your_neon_postgres_connection_string

# Optional: Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

### Deployment Options

#### Option 1: Railway (Recommended for beginners)

1. **Prepare your repository**:
   - Ensure all backend files are in the repository
   - Include the `backend/requirements.txt` file
   - Add your `.env` file to `.gitignore` (do not commit secrets!)

2. **Deploy to Railway**:
   - Connect your GitHub repository to Railway
   - Set the environment variables in Railway's dashboard
   - Configure the build command: `pip install -r backend/requirements.txt`
   - Set the start command: `uvicorn api.src.main:app --host 0.0.0.0 --port $PORT`

#### Option 2: Vercel

1. **Configure Vercel project**:
   - Link your GitHub repository
   - Set framework preset to "Other"
   - Add build command: `pip install -r backend/requirements.txt`
   - Add output directory if needed

2. **Set environment variables** in Vercel dashboard

#### Option 3: Self-hosted

1. **Install dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. **Run the application**:
   ```bash
   uvicorn api.src.main:app --host 0.0.0.0 --port 8000
   ```

### Database Setup

The application will automatically create necessary tables on first run. Ensure your Neon Postgres database is accessible.

### Vector Store Setup

On first run, the application will create the required Qdrant collection automatically.

## Frontend Integration

### Docusaurus Configuration

1. **Add the chat widget loader** to your Docusaurus site:
   - Copy `frontend/static/js/chat-widget-loader.js` to your `static/js/` directory
   - The widget will automatically load on all pages

2. **Configure the API URL**:
   - If your backend is hosted separately, update the API URL in the widget configuration
   - Or set a global configuration variable before the script loads:
   ```html
   <script>
     window.CHAT_WIDGET_CONFIG = {
       apiUrl: 'https://your-backend-domain.com/api'
     };
   </script>
   ```

### Customization

You can customize the widget by modifying the CSS in the loader script or adding custom styles to your Docusaurus site.

## Document Ingestion

### Initial Ingestion

After deployment, you need to ingest your documentation:

1. **Trigger ingestion** via the API:
   ```bash
   curl -X POST https://your-backend-domain.com/api/v1/ingest
   ```

2. **Monitor the process**:
   - Check your application logs
   - Verify documents are appearing in Qdrant
   - Test queries to ensure content is accessible

### Scheduled Updates

Set up a scheduled job to periodically check for document updates:

```bash
# Example cron job to check for updates daily
0 2 * * * curl -X POST https://your-backend-domain.com/api/v1/ingest
```

## GitHub Pages Deployment

### For Docusaurus Site

If using GitHub Pages for your documentation:

1. **Build your site**:
   ```bash
   cd website
   npm run build
   ```

2. **Configure GitHub Pages**:
   - Go to your repository settings
   - Navigate to Pages section
   - Select source as "GitHub Actions" or "Deploy from a branch"
   - If using a branch, select `gh-pages`

3. **Create GitHub Actions workflow** (optional):
   ```yaml
   name: Deploy Docusaurus to GitHub Pages

   on:
     push:
       branches: [main]

   jobs:
     deploy:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v2
         - uses: actions/setup-node@v3
           with:
             node-version: 18
         - name: Install dependencies
           run: |
             cd website
             npm ci
         - name: Build site
           run: |
             cd website
             npm run build
         - name: Deploy to GitHub Pages
           uses: peaceiris/actions-gh-pages@v3
           with:
             github_token: ${{ secrets.GITHUB_TOKEN }}
             publish_dir: ./website/build
   ```

## Monitoring and Maintenance

### Health Checks

Monitor your backend with the health endpoint:
```
GET https://your-backend-domain.com/api/v1/health
```

### Logging

Enable detailed logging in production:
- Set `LOG_LEVEL=INFO` or `LOG_LEVEL=DEBUG` in your environment
- Monitor application logs for errors
- Set up alerts for critical errors

### Performance

- Monitor response times for queries
- Track the number of indexed documents
- Watch for rate limiting issues with OpenAI API

## Troubleshooting

### Common Issues

#### Backend Not Responding
- Check that environment variables are correctly set
- Verify database and vector store connectivity
- Review application logs for errors

#### Chat Widget Not Loading
- Confirm the loader script is included in your site
- Check browser console for JavaScript errors
- Verify API endpoint is accessible (CORS issues)

#### No Results for Queries
- Ensure documents have been ingested into the vector store
- Verify the ingestion process completed successfully
- Check that your queries match the content in documents

#### Slow Response Times
- Optimize your vector store configuration
- Consider upgrading your API plan if hitting rate limits
- Review the size and complexity of retrieved context

### Debugging Steps

1. **Check health endpoint**: `GET /api/v1/health`
2. **Verify document indexing**: `GET /api/v1/sources`
3. **Test simple query**: `POST /api/v1/query` with basic question
4. **Review logs** for detailed error information

## Scaling Considerations

### Traffic Growth
- Plan for increased API usage as traffic grows
- Consider caching strategies for common queries
- Monitor costs as usage increases

### Document Volume
- The system is designed to handle growing document sets
- Performance may vary with extremely large collections
- Consider partitioning strategies for very large books

## Security Best Practices

- Never commit API keys or secrets to version control
- Use environment variables for all sensitive configuration
- Implement proper CORS settings for your domain
- Regularly rotate API keys
- Monitor for unusual usage patterns