import os
import time
from datetime import datetime, timedelta, timezone
import requests
from google import genai

OPENALEX_URL = "https://api.openalex.org/works"
POLITE_POOL_EMAIL = os.getenv("OPENALEX_EMAIL", "agent_assistant@okara_university.edu")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-3.5-flash-lite")


def get_client():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "Gemini API key missing. Set GEMINI_API_KEY in Hugging Face Space Secrets or environment variables."
        )
    return genai.Client(api_key=key)


def ask_gemini(prompt):
    max_retries = 5
    base_delay = 2
    for attempt in range(max_retries):
        try:
            active_client = get_client()
            response = active_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config={
                    "temperature": 0.2,
                    "max_output_tokens": 6000,
                },
            )
            if not response.text:
                raise RuntimeError("Empty Gemini response.")
            return response.text
        except Exception as error:
            err_str = str(error)
            if "503" in err_str or "429" in err_str or "UNAVAILABLE" in err_str:
                delay = base_delay * (2 ** attempt)
                time.sleep(delay)
            else:
                raise error
    raise RuntimeError("Failed to connect to Gemini after retries.")


def reconstruct_abstract(inverted_index):
    if not inverted_index:
        return ""
    words = {}
    for word, positions in inverted_index.items():
        for position in positions:
            words[position] = word
    return " ".join(words[position] for position in sorted(words))


def search_research_papers(topic, limit=30):
    if not topic or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    params = {
        "search": topic,
        "per_page": min(max(int(limit), 1), 100),
        "sort": "relevance_score:desc",
        "select": (
            "id,doi,title,publication_year,"
            "publication_date,authorships,"
            "abstract_inverted_index,cited_by_count,"
            "primary_location,open_access"
        ),
    }

    headers = {
        "User-Agent": f"AcademicResearchAgent/1.0 (mailto:{POLITE_POOL_EMAIL})"
    }

    response = requests.get(
        OPENALEX_URL,
        params=params,
        headers=headers,
        timeout=45,
    )
    response.raise_for_status()
    results = response.json().get("results", [])

    papers = []
    seen = set()

    for item in results:
        title = (item.get("title") or "").strip()
        if not title:
            continue

        paper_id = item.get("id")
        if paper_id in seen:
            continue
        seen.add(paper_id)

        authors = []
        for author in item.get("authorships", []):
            name = (author.get("author") or {}).get("display_name")
            if name:
                authors.append(name)

        location = item.get("primary_location") or {}
        source = (location.get("source") or {}).get("display_name") if location else None

        doi = item.get("doi") or ""
        paper_url = doi or paper_id
        if paper_url and not paper_url.startswith("http"):
            paper_url = "https://openalex.org/" + paper_url

        papers.append({
            "id": paper_id,
            "title": title,
            "year": item.get("publication_year"),
            "date": item.get("publication_date"),
            "authors": ", ".join(authors),
            "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
            "citations": item.get("cited_by_count", 0),
            "venue": source or "Not available",
            "doi": doi,
            "url": paper_url,
            "open_access": (item.get("open_access") or {}).get("is_oa", False),
        })

    return papers


def prepare_research_context(papers, max_chars=35000):
    context = []
    total_chars = 0

    for index, paper in enumerate(papers, 1):
        abstract = paper["abstract"] or "Abstract not available."
        record = f"""
[PAPER {index}]

Title: {paper['title']}

Year: {paper['year']}

Authors: {paper['authors']}

Venue: {paper['venue']}

Citations: {paper['citations']}

Abstract: {abstract[:1800]}

Source: {paper['url']}
"""
        if total_chars + len(record) > max_chars:
            break

        context.append(record)
        total_chars += len(record)

    return "\n".join(context)


def prepare_reference_list(papers):
    references = []
    for index, paper in enumerate(papers, 1):
        references.append(
            f"[PAPER {index}] "
            f"{paper['title']} "
            f"({paper['year']}) "
            f"| {paper['authors']} "
            f"| {paper['url']}"
        )
    return "\n".join(references)


def run_research_agent(agent_name, instructions, topic, papers):
    if not papers:
        raise ValueError("No research papers available.")

    research_context = prepare_research_context(papers)

    prompt = f"""
You are {agent_name}.
You are working inside an academic
Agentic AI Research Assistant.

RESEARCH TOPIC:
{topic}

YOUR TASK:
{instructions}

AVAILABLE RESEARCH RECORDS:

{research_context}

STRICT RESEARCH RULES:

1. Use the supplied research records as evidence.
2. Never invent publications or authors.
3. Do not fabricate research findings.
4. Cite evidence using [PAPER 1], [PAPER 2], etc.
5. Clearly distinguish evidence from interpretation.
6. Mention when an abstract or important information
   is unavailable.
7. Do not claim absolute research novelty.
8. Use professional academic English.
9. Avoid unsupported historical claims.
"""

    max_retries = 5
    base_delay = 2

    for attempt in range(max_retries):
        try:
            api_client = get_client()
            response = api_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config={
                    "temperature": 0.2,
                    "max_output_tokens": 6000,
                },
            )
            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")
            return response.text
        except Exception as error:
            err_str = str(error)
            if "503" in err_str or "429" in err_str or "UNAVAILABLE" in err_str:
                delay = base_delay * (2 ** attempt)
                time.sleep(delay)
            else:
                raise RuntimeError(f"{agent_name} failed: {error}") from error

    raise RuntimeError(
        f"{agent_name} failed due to rate limits or system overload after {max_retries} attempts."
    )


def literature_discovery_agent(topic, papers):
    instructions = """

Analyze the retrieved academic literature.

Generate the following sections:

1. Research Topic Overview
2. Major Research Themes
3. Research Methodologies
4. Important Findings
5. Comparison of Existing Studies
6. Important Publications
7. Limitations of Retrieved Literature

Identify relationships between papers.

Explain how different studies contribute
to the selected research topic.

Support important statements with
paper references.

"""
    return run_research_agent("Literature Discovery Agent", instructions, topic, papers)


def research_evolution_agent(topic, papers):
    instructions = """

You are the CORE Research Evolution Tracker.

Your main responsibility is to explain
how the selected research field has evolved.

Analyze publications chronologically.

Generate these sections:

1. EARLY RESEARCH DEVELOPMENT

Identify early research directions
represented in the retrieved literature.

2. RESEARCH DEVELOPMENT OVER TIME

Organize the publications into chronological
periods based on available publication years.

3. EVOLUTION OF RESEARCH THEMES

Explain which themes appeared,
developed or became more prominent.

4. METHODOLOGICAL EVOLUTION

Compare research methods and techniques
across different periods.

5. DEVELOPMENT OF APPLICATIONS

Explain how the applications of the
research field changed over time,
where supported by the records.

6. IMPORTANT RESEARCH MILESTONES

Identify significant developments
and link them to relevant publications.

7. CURRENT RESEARCH DIRECTIONS

Identify recent themes and approaches
in the retrieved publications.

8. FUTURE RESEARCH DIRECTIONS

Suggest possible future directions
based on observed developments.

9. COMPLETE EVOLUTION SUMMARY

Explain the overall development
of the research field.

IMPORTANT:

Do not invent historical stages.

Do not assume that a method first appeared
in the earliest paper retrieved.

Distinguish actual publication evidence
from AI interpretation.

Cite relevant records using [PAPER n].

"""
    return run_research_agent("Research Evolution Tracker", instructions, topic, papers)


def research_monitoring_agent(topic, previous_papers, days=180):
    start_date = (datetime.now(timezone.utc) - timedelta(days=days)).date().isoformat()

    params = {
        "search": topic,
        "filter": f"from_publication_date:{start_date}",
        "per_page": 30,
        "sort": "publication_date:desc",
    }

    headers = {
        "User-Agent": f"AcademicResearchAgent/1.0 (mailto:{POLITE_POOL_EMAIL})"
    }

    response = requests.get(
        OPENALEX_URL,
        params=params,
        headers=headers,
        timeout=45,
    )
    response.raise_for_status()

    records = response.json().get("results", [])
    previous_ids = {p["id"] for p in previous_papers}

    new_papers = []
    for item in records:
        paper_id = item.get("id")
        if not paper_id or paper_id in previous_ids:
            continue

        title = (item.get("title") or "").strip()
        if not title:
            continue

        authors = []
        for author in item.get("authorships", []):
            name = (author.get("author") or {}).get("display_name")
            if name:
                authors.append(name)

        location = item.get("primary_location") or {}
        source = (location.get("source") or {}).get("display_name") if location else None

        doi = item.get("doi") or ""
        paper_url = doi or paper_id
        if paper_url and not paper_url.startswith("http"):
            paper_url = "https://openalex.org/" + paper_url

        new_papers.append({
            "id": paper_id,
            "title": title,
            "year": item.get("publication_year"),
            "date": item.get("publication_date"),
            "authors": ", ".join(authors),
            "abstract": reconstruct_abstract(item.get("abstract_inverted_index")),
            "citations": item.get("cited_by_count", 0),
            "venue": source or "Not available",
            "doi": doi,
            "url": paper_url,
            "open_access": (item.get("open_access") or {}).get("is_oa", False),
        })

    if not new_papers:
        return {
            "new_papers": [],
            "analysis": "No additional records were found.",
        }

    analysis = run_research_agent(
        "Research Monitoring Agent",
        """
Analyze the newly retrieved research publications.

Explain:

1. New research developments.
2. New methodologies.
3. Emerging research themes.
4. Differences from earlier literature.
5. Important new applications.

Do not invent comparisons or findings.
""",
        topic,
        new_papers,
    )

    return {
        "new_papers": new_papers,
        "analysis": analysis,
    }


def research_gap_agent(topic, papers):
    instructions = """

Analyze the retrieved literature
to identify potential research gaps.

Generate:

1. Research Limitations

Extract limitations explicitly reported
in the retrieved publications.

2. Methodological Limitations

Compare research methods and identify
limitations supported by the records.

3. Dataset Limitations

Identify dataset-related issues
where information is available.

4. Less-Explored Areas

Suggest areas that appear less explored
within the retrieved literature.

5. Potential Research Gaps

Develop possible gaps using
the available evidence.

6. Research Questions

Suggest five research questions
with supporting paper references.

7. Recommendations

Explain what additional studies,
datasets or publications are needed
to validate the suggested gaps.

IMPORTANT:

Clearly separate explicitly reported
limitations from AI-generated hypotheses.

Never claim that a research topic
has never been investigated.

Never guarantee absolute novelty.

"""
    return run_research_agent("Research Gap Assessment Agent", instructions, topic, papers)


def research_report_agent(topic, papers, literature, evolution, monitoring, gaps):
    references = prepare_reference_list(papers)

    prompt = f"""

You are the Academic Research Report Generator.

Prepare a complete Research Intelligence Report.

RESEARCH TOPIC:
{topic}

Use the following agent outputs:

LITERATURE DISCOVERY:
{literature}

RESEARCH EVOLUTION:
{evolution}

RESEARCH MONITORING:
{monitoring}

RESEARCH GAP ASSESSMENT:
{gaps}

AVAILABLE REFERENCES:
{references}

REPORT STRUCTURE:

# Research Intelligence Report

## 1. Executive Summary

## 2. Introduction

## 3. Research Topic Overview

## 4. Literature Review

## 5. Research Themes

## 6. Research Evolution Timeline

## 7. Methodological Development

## 8. Recent Research Developments

## 9. Potential Research Gaps

## 10. Suggested Research Questions

## 11. Research Limitations

## 12. Conclusion

## 13. References

REQUIREMENTS:

- Academic English.
- Clear section organization.
- No fabricated references.
- Cite supplied papers using [PAPER n].
- Distinguish retrieved evidence from AI interpretation.
- Do not claim absolute novelty.
- Preserve the limitations of the retrieved literature.

"""
    return ask_gemini(prompt)
