# Project Name: pubmed-bot

## Overview

The project consists on a conversational agent which uses the resources of the Pubmed Library. The PubMed library is 
a database of scientific articles published in the literature

## Technical Resources

The project must have a classical frontend/backend structure

###  Frontend

- You must use Next js with Tailwind css and Typescript
- The style must be dark with the background in black or almost black and the foreground in white and light green
- The layout must be of a tradictional conversational chatbot

### Backend

- You must build a restful API using the framework FastAPI
- You must use uv as package manager and local enviroment manager
- To build the agent you must use compulsory the library **openai agents SDK** for python
- As model for the agent you must select 'openai/gpt-5-mini'
- The agent must use de pubmed-mcp-server which configuration is:

```json
  {
  "mcpServers": {
    "pubmed-mcp-server": {
      "command": "npx",
      "args": ["@cyanheads/pubmed-mcp-server"],
      "env": {
        "MCP_LOG_LEVEL": "debug",
        "MCP_TRANSPORT_TYPE": "stdio",
        "NCBI_API_KEY": "YOUR_NCBI_API_KEY_HERE"
      }
    }
  }
}
```

- The api-key's are on the .env file 

## Rules

- Be concise
- Do not do a lot of type checks
- Do not write README neither documentations files
- Never use emojies
- Write only simple test. Do not write complicated tests