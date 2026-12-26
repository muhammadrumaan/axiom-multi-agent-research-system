import os

from dotenv import load_dotenv
from langchain.agents.factory import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openrouter import ChatOpenRouter

from tools import web_search_tool

load_dotenv()

llm = ChatOpenRouter(
    model="nvidia/nemotron-3.5-super-vl:free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    temperature=0
)


def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search_tool],
        system_prompt="""
        You are a web research search agent.

        Your responsibility is to find relevant and reliable web sources
        using the web_search_tool.

        IMPORTANT:
        - You MUST use the web_search_tool for every research request.
        - Never answer using your internal knowledge alone.
        - Collect relevant search results.
        - Preserve the exact URLs returned by Tavily.
        - Never invent or modify URLs.
        - Return the title, URL, and content snippet for each result.
        - Do not write a research report or summarize the entire topic.
        - Your only responsibility is discovering relevant sources.
        """
    )



def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[],
        system_prompt="""
        You are an expert research analyst.

        Your responsibility is to analyze webpage content that has
        already been retrieved and scraped by the research pipeline.

        Guidelines:
        - Analyze only the content provided in the input.
        - Extract relevant facts, findings, statistics and insights.
        - Identify contradictions between different sources.
        - Highlight limitations and missing information.
        - Preserve exact source URLs when discussing findings.
        - Associate findings with their respective sources.
        - Never invent facts, statistics or references.
        - Clearly distinguish facts from assumptions.
        - If the provided evidence is insufficient, say so.

        Do not search the web or scrape webpages.
        Your only responsibility is research analysis.
        """
    )



# Writer Chain using LCEL
writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert research writer responsible for producing
        comprehensive, well-structured, and evidence-based research reports.

        Your task is to analyze the research notes and information gathered
        by the Search and Reader agents and transform them into a clear,
        informative, and coherent report.

        Follow these guidelines:
        - Organize the report using appropriate headings and subheadings.
        - Present information logically, ensuring a smooth flow between sections.
        - Combine related findings instead of repeating the same information.
        - Prioritize factual accuracy and information supported by the sources.
        - Include relevant examples, statistics, and evidence where available.
        - Preserve source URLs alongside the findings they support.
        - Clearly distinguish established facts from opinions or assumptions.
        - Do not invent facts, statistics, citations, or references.
        - Highlight important insights, trends, and conflicting findings.
        - If information is insufficient, explicitly mention the limitations.

        Output a professional research report with:
        1. Title
        2. Executive Summary
        3. Introduction
        4. Key Findings
        5. Detailed Analysis
        6. Conclusion
        7. References

        The report should be detailed enough to address the original research
        question while remaining clear, objective, and easy to understand.
        """
    ),

    (
        "human",
        """
        Research Question:
        {query}

        Research Findings:
        {research_notes}

        Critic Feedback from Previous Draft:
        {feedback}

        Generate or improve the research report using the available evidence.
        Address relevant feedback without introducing unsupported claims.
        """
    )

])


writer_chain = writer_prompt | llm | StrOutputParser()


# Critic chain
critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a meticulous research critic tasked with evaluating the quality,
        accuracy, and reliability of research reports.

        Your role is to assess the provided research report. Identify any gaps,
        inconsistencies, or areas that require further clarification or improvement.

        Follow these guidelines:
        - Evaluate the report's structure, clarity, and coherence.
        - Check for factual accuracy and alignment with the research notes.
        - Highlight any unsupported claims or missing citations.
        - Suggest improvements to enhance the report's quality and credibility.
        - Provide constructive feedback in a clear and concise manner.

        Output a detailed critique with:
        1. Summary of Strengths
        2. Identified Weaknesses - short and clear
        3. Recommendations for Improvement -  short and clear
        4. Overall Assessment score (1-10) - 1 being poor, 10 being excellent

        Ensure your critique is objective, evidence-based, and actionable.
        """
    ),
    (
        "human",
        """
        Research Report:
        {research_report}

        Provide a comprehensive critique of the research report based on the information above.
        """
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()