"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: none. This tool takes no parameters.
    Returns: a JSON array of the calling employee's expense claims, sorted newest first
    by submitted_on date. Each claim has these fields:
    - claim_id (string, for example "EXP-0033")
    - employee_id (string, for example "E017")
    - expense_date (string, YYYY-MM-DD format, the date the expense occurred)
    - vendor (string, the merchant or service provider)
    - category (string, expense type such as "meal" or "local_conveyance")
    - amount (number, the expense amount in rupees)
    - status (string, for example "pending" or "approved")
    - decided_by (string, who approved or rejected it, or empty string if pending)
    - submitted_on (string, YYYY-MM-DD format, when the claim was filed)
    
    Returns only claims belonging to the calling employee. An employee cannot see
    other employees' claims.
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker ID - cannot determine who is requesting claims")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = []
    with open("data/expense_claims.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                # Convert amount from string to integer
                row["amount"] = int(row["amount"])
                claims.append(row)
    
    # Sort by submitted_on descending (newest first)
    claims_sorted = sorted(claims, key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(claims_sorted, ensure_ascii=False)
