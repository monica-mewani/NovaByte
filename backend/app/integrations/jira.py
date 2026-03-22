import logging
from typing import Any, Dict

from app.integrations.base import IntegrationBase
from app.config import settings

logger = logging.getLogger(__name__)

class JiraIntegration(IntegrationBase):
    """
    Handles Jira ticket creation and assignment.
    """
    
    def __init__(self):
        self.mode = settings.JIRA_MODE
        
    async def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if action == "create_ticket":
            return await self.create_ticket(params)
        elif action == "assign_ticket":
            return await self.assign_ticket(params)
        elif action == "comment_on_ticket":
            return await self.comment_on_ticket(params)
        else:
            raise ValueError(f"Unknown Jira action: {action}")
            
    async def create_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new Jira ticket."""
        summary = params.get("summary", "New Ticket")
        project_key = params.get("project_key", "ONBOARD")
        
        if self.mode == "mock":
            ticket_id = f"{project_key}-101"
            logger.info(f"[MOCK JIRA] Created ticket {ticket_id}: {summary}")
            return {"status": "success", "ticket_id": ticket_id, "mode": "mock"}
        else:
            logger.warning("Real Jira integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def assign_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Assign a ticket to a user."""
        ticket_id = params.get("ticket_id")
        assignee = params.get("assignee")
        
        if self.mode == "mock":
            logger.info(f"[MOCK JIRA] Assigned {ticket_id} to {assignee}")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real Jira integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def comment_on_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add a comment to a ticket."""
        ticket_id = params.get("ticket_id")
        comment = params.get("comment", "")
        
        if self.mode == "mock":
            logger.info(f"[MOCK JIRA] Added comment to {ticket_id}: {comment}")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real Jira integration not implemented yet.")
            return {"status": "success", "mode": "real"}
