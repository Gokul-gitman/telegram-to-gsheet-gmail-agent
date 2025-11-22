import sys
import asyncio
import logging
import re
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP

# Google helpers (blocking)
from google_mcp_server import (
    get_creds,
    create_spreadsheet,
    write_values_to_sheet,
    make_file_public_anyone_with_link,
    send_gmail_text,
)

logger = logging.getLogger("mcp_google")
logging.basicConfig(level=logging.INFO)

mcp = FastMCP("Google Suite")

@mcp.tool()
def create_and_publish_sheet(
    title: str,
    values: List[List[Any]],
    range_name: str = "Sheet1!A1",
    make_public: bool = True,
) -> Dict[str, Any]:
    """
    Create a Google Sheet, write data, and optionally make it public.

    Args:
        title: The title of the new Google Sheet
        values: A list of lists representing rows to write into the sheet
        range_name: The A1 range where the data should be written (default: "Sheet1!A1")
        make_public: Whether to make the sheet viewable by anyone with the link (default: True)

    Returns:
        A dictionary containing:
            - spreadsheet_id: The ID of the created Google Sheet
            - spreadsheet_url: The full URL of the created sheet
            - create_response: Raw API response from the sheet creation step
            - write_response: Raw API response from writing data
            - public_response: Raw API response from making the sheet public (if enabled)
            - error: Error message, if an exception occurred

    Raises:
        ValueError: If the Google Sheets API response does not include a spreadsheet ID
        Exception: For any unexpected errors during creation, writing, or permission update
    """

    result: Dict[str, Any] = {}

    try:
        # Step 1: Get credentials
        creds = get_creds()

        # Step 2: Create the spreadsheet
        create_resp = create_spreadsheet(title, creds)
        spreadsheet_id = (
            create_resp.get("spreadsheetId")
            or create_resp.get("id")
            or create_resp.get("sheetId")
        )
        spreadsheet_url = create_resp.get("spreadsheetUrl") or f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}"

        result["spreadsheet_id"] = spreadsheet_id
        result["spreadsheet_url"] = spreadsheet_url
        result["create_response"] = create_resp

        if not spreadsheet_id:
            raise ValueError("create_spreadsheet did not return a spreadsheet ID")

        # Step 3: Write the provided values
        write_resp = write_values_to_sheet(spreadsheet_id, values, creds, range_name)
        result["write_response"] = write_resp

        # Step 4: Optionally make the sheet public
        if make_public:
            public_resp = make_file_public_anyone_with_link(spreadsheet_id, creds)
            result["public_response"] = public_resp

        return result

    except Exception as e:
        result["error"] = str(e)
        return result


@mcp.tool()
async def send_email(to: str, subject: str, body_text: str, sender: str = "me") -> Dict[str, Any]:
    """
    Send an email using the Gmail API.

    Args:
        to: The recipient email address
        subject: The subject line of the email
        body_text: The plain text body content of the email
        sender: The sender email address (default: "me" — uses the authenticated account)

    Returns:
        A dictionary containing the Gmail API response, including:
            - id: The unique ID of the sent message
            - threadId: The ID of the thread containing the message
            - labelIds: Gmail labels applied to the message
            - other metadata fields returned by the API

    Raises:
        Exception: If sending the email fails due to invalid credentials, network issues, or API errors
    """
    creds = await asyncio.to_thread(get_creds)
    resp = await asyncio.to_thread(send_gmail_text, to, subject, body_text, creds, sender)
    return resp

"""
# ------------------ markdown table parsing (tolerant) ------------------
def parse_markdown_tables(markdown: str) -> List[List[List[str]]]:
    ...  # original implementation (commented out)
    
# ------------------ LLM reformatter (ModelManager) ------------------
from modules.model_manager import ModelManager
model = ModelManager()

@mcp.tool()
async def reformat_table_markdown(text: str) -> Dict[str, Any]:
    ...  # original implementation (commented out)

# ------------------ extract_table_to_sheet tool (with fallback) ------------------
@mcp.tool()
async def extract_table_to_sheet(title: Optional[str], markdown: str, table_index: int = 0, recipient: Optional[str] = None, llm_fallback: bool = True) -> Dict[str, Any]:
    ...  # original implementation (commented out)

# ------------------ URL->table wrapper ------------------
import httpx
from bs4 import BeautifulSoup

@mcp.tool()
async def extract_table_from_url_and_sheet(url: str, table_number: int = 1, title: Optional[str] = None, recipient: Optional[str] = None, timeout: float = 20.0) -> Dict[str, Any]:
    ...  # original implementation (commented out)
"""

# ------------------ runner ----------------
if __name__ == "__main__":
    print("mcp_server_1.py starting")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()
    else:
        mcp.run(transport="stdio")

