import json
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser

# 1. Define structured schema with Pydantic
class PressNote(BaseModel):
    headline: str = Field(description="Press release headline")
    dateline: str = Field(description="Location and date")
    body: str = Field(description="Main body of the press release")
    quotes: list[str] = Field(description="List of quotes in the note")
    boilerplate: str = Field(description="Boilerplate text")
    contact: str = Field(description="Contact information")

# 2. Initialize OpenAI model
llm = ChatOpenAI(
    model="gpt-4",               # or "gpt-3.5-turbo"
    temperature=0.7,
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

# 3. Set up parser and prompt
parser = PydanticOutputParser(pydantic_object=PressNote)
template = """
Generate a professional Telugu press release following this JSON schema:
{format_instructions}

Input data:
Headline: {headline}
Body: {body}
Quotes: {quote}
Boilerplate: {boilerplate}
Contact: {contact}
"""
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant that outputs JSON matching the given schema."),
    ("user", template),
])
prompt = prompt.partial(format_instructions=parser.get_format_instructions())

# 4. Compose the chain: prompt -> LLM -> structured output
chain = prompt | llm | parser

# 5. Load parsed notes and generate
in_path = Path("parsed_notes/press_notes.jsonl")
out_dir = Path("generated_notes")
out_dir.mkdir(exist_ok=True)

with in_path.open(encoding="utf-8") as f:
    notes = [json.loads(line) for line in f]

for i, data in enumerate(notes[:3], start=1):
    try:
        result: PressNote = chain.invoke(data)
    except Exception as e:
        print(f"⚠️ Error generating note {i}: {e}")
        continue

    # Save cleaned output
    md = (
        f"# {result.headline}\n"
        f"**{result.dateline}**\n\n"
        f"{result.body}\n\n"
        + "\n".join(f"> {q}" for q in result.quotes) + "\n\n"
        f"{result.boilerplate}\n\n"
        f"Contact: {result.contact}"
    )

    file = out_dir / f"press_note_{i}.md"
    file.write_text(md, encoding="utf-8")
    print(f"✅ Generated {file}")
