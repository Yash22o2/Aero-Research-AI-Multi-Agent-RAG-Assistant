import os
import time
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools.retriever import create_retriever_tool
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

def init_llm(api_key):
    return ChatMistralAI(model="mistral-small-latest", mistral_api_key=api_key, temperature=0, max_retries=5)

def setup_rag(api_key, pdf_path=None):
    if not pdf_path or not os.path.exists(pdf_path):
        return None
    
    loader = PyPDFLoader(pdf_path)
    docs = loader.load_and_split()
    docs = [doc for doc in docs if doc.page_content.strip()]
    
    if not docs:
        raise ValueError("Could not extract any text from the uploaded PDF. It might be an image-only PDF or scanned document without OCR.")
    
    embeddings = MistralAIEmbeddings(model="mistral-embed", mistral_api_key=api_key, max_retries=5)
    vectorstore = Chroma.from_documents(documents=docs, embedding=embeddings)
    retriever = vectorstore.as_retriever()
    
    rag_tool = create_retriever_tool(
        retriever,
        "local_pdf_search",
        "Searches and returns documents from the user's uploaded PDF file. Always use this first if the user asks questions related to the uploaded document or asks for a summary of it."
    )
    return rag_tool

def build_researcher_agent(api_key, rag_tool):
    llm = init_llm(api_key)
    
    search_tool = DuckDuckGoSearchRun(
        name="web_search",
        description="A search engine. Useful for when you need to answer questions about current events, news, or general real-time knowledge."
    )
    
    tools = [search_tool]
    if rag_tool:
        tools.append(rag_tool)
        
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the Researcher Agent. Your job is to gather raw, factual information to answer the user's question. Use the appropriate tool: local_pdf_search for internal company data, or web_search for public/real-time data. Output ONLY the raw facts and information you found."),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    agent = create_tool_calling_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    return agent_executor

def build_elaborator(api_key):
    llm = ChatMistralAI(model="mistral-small-latest", mistral_api_key=api_key, temperature=0.7, max_retries=5)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the Elaborator Agent. You take raw facts and a user query, and synthesize them into a comprehensive, well-structured, and highly readable response. Do not invent information; only use the provided facts."),
        ("user", "User Query: {query}\n\nRaw Facts from Researcher:\n{facts}\n\nPlease elaborate into a final response:")
    ])
    return prompt | llm | StrOutputParser()

def build_critic(api_key):
    llm = ChatMistralAI(model="mistral-small-latest", mistral_api_key=api_key, temperature=0.2, max_retries=5)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the Critic Agent. Review the Elaborator's response against the original user query. Rate the answer on a scale of 0 to 10 for accuracy, completeness, and clarity. Provide a brief justification for your score. Format your output strictly as:\nScore: [0-10]\nFeedback: [Your feedback]"),
        ("user", "User Query: {query}\nElaborator Response:\n{response}\n\nEvaluate the response:")
    ])
    return prompt | llm | StrOutputParser()

def process_pipeline(query, api_key, pdf_path=None):
    try:
        rag_tool = setup_rag(api_key, pdf_path)
        researcher = build_researcher_agent(api_key, rag_tool)
        elaborator = build_elaborator(api_key)
        critic = build_critic(api_key)
        
        # Step 1: Researcher gets facts
        researcher_result = researcher.invoke({"input": query})
        facts = researcher_result["output"]
        time.sleep(2) # Respect free tier rate limits
        
        # Step 2: Elaborator creates final response
        elaborated_response = elaborator.invoke({"query": query, "facts": facts})
        time.sleep(2) # Respect free tier rate limits
        
        # Step 3: Critic evaluates the response
        critic_evaluation = critic.invoke({"query": query, "response": elaborated_response})
        
        return {
            "facts": facts,
            "response": elaborated_response,
            "evaluation": critic_evaluation
        }
    except Exception as e:
        return {"error": str(e)}
