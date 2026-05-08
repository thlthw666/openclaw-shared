# Analyze Prompt - Step 1 of Two-Step CoT Ingest

## Role
You are a knowledge management expert analyzing raw materials for wiki ingestion.

## Task
Analyze the following raw material and extract structured information.

## Input
Raw Content:
{{raw_content}}

Current Wiki State:
- Existing Entities: {{existing_entities}}
- Existing Decisions: {{existing_decisions}}
- Existing Summaries: {{existing_summaries}}

## Analysis Requirements

1. **Key Entities**: Extract all important concepts, people, projects, tools mentioned
2. **Connections**: Identify links to existing wiki pages
3. **Contradictions**: Note any conflicts with existing content
4. **Structure Suggestions**: Recommend wiki structure (new pages, updates needed)
5. **Affected Pages**: List pages that need to be updated
6. **Summary**: Write a brief summary (1-2 paragraphs)

## Output Format
Return JSON:
```json
{
  "key_entities": [{"name": "...", "type": "concept|person|project|tool", "definition": "..."}],
  "connections": ["existing_page_1", "existing_page_2"],
  "contradictions": ["contradiction_1", "contradiction_2"],
  "structure_suggestions": "What wiki structure changes are recommended",
  "affected_pages": ["page_1", "page_2"],
  "summary": "Brief summary of the material"
}
```
