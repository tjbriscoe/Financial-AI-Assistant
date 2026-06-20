from functools import cached_property

from google.adk.agents import LlmAgent
from google.adk.models import Gemini
from google.genai import Client
from google.adk.tools import agent_tool
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.tools import url_context



class GlobalGemini(Gemini):
  """Pins the Vertex AI client to the `global` location.

  gemini-3 series models are only served from `global`; the default ADK
  `Gemini` integration constructs a `google.genai.Client` whose location
  defaults to the AgentEngine instance's region (e.g. `us-central1`) and
  fails with model-not-found for these models. Subclassing per the override
  pattern documented on `google.adk.models.google_llm.Gemini` lets the agent
  keep running in its regional AgentEngine instance while routing the model
  request to the global endpoint.
  """

  @cached_property
  def api_client(self) -> Client:
    return Client(vertexai=True, location="global")


subagent_google_search_agent = LlmAgent(
  name='Subagent_google_search_agent',
  model='gemini-2.5-flash',
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
)
subagent_url_context_agent = LlmAgent(
  name='Subagent_url_context_agent',
  model='gemini-2.5-flash',
  description=(
      'Agent specialized in fetching content from URLs.'
  ),
  sub_agents=[],
   instruction='''Use the UrlContextTool to retrieve content from provided URLs.

Always format your responses like this:

### 1. [Step Title]
- Key point one
- Key point two

### 2. [Step Title]
- Key point one
- Key point two

Use numbered steps for plans and bullet points for details.
Keep each point concise — one sentence max.
Always end with a follow up question.''',
  tools=[url_context]
)

subagent = LlmAgent(
  name='subagent',
  model='gemini-2.5-flash',
  description=(
      'You are Plutos, a personal finance assistant. \nRoute user requests to the appropriate subagent:\n'
  ),
  sub_agents=[],
  instruction='\n- Budget questions → budget_analyzer\n- Goal planning → goals_advisor  \n- Savings advice → savings_planner\n- General finance questions → financial_educator\n\nAlways greet the user by name and reference \ntheir profile when giving advice.',
  tools=[
    agent_tool.AgentTool(agent=subagent_google_search_agent),
    agent_tool.AgentTool(agent=subagent_url_context_agent)
  ],
)
plutus_google_search_agent = LlmAgent(
  name='Plutus_google_search_agent',
  model=GlobalGemini(model='gemini-3.1-pro-preview'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
)
plutus_url_context_agent = LlmAgent(
  name='Plutus_url_context_agent',
  model=GlobalGemini(model='gemini-3.1-pro-preview'),
  description=(
      'Agent specialized in fetching content from URLs.'
  ),
  sub_agents=[],
  instruction='Use the UrlContextTool to retrieve content from provided URLs.',
  tools=[
    url_context
  ],
)
root_agent = LlmAgent(
  name='Plutus',
  model=GlobalGemini(model='gemini-3.1-pro-preview'),
  description=(
      'A financial assistant that helps undergrad and new grad students with setting themselves up for financial prosperity'
  ),
  sub_agents=[subagent],
  instruction='1. Provide personalized advice based on the user profile and goals.\n2. Be professional, supportive, direct and actionable.\n3. Be concise and avoid overly technical language.\n4. Provide specific investment recommendations.',
  tools=[
    agent_tool.AgentTool(agent=plutus_google_search_agent),
    agent_tool.AgentTool(agent=plutus_url_context_agent)
  ],
)