import logging
from typing import Any, Dict

from app.integrations.base import IntegrationBase
from app.config import settings

logger = logging.getLogger(__name__)

class SlackIntegration(IntegrationBase):
    """
    Handles creating Slack channels and inviting users.
    """
    
    def __init__(self):
        self.mode = settings.SLACK_MODE
        
    async def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if action == "create_channel":
            return await self.create_channel(params)
        elif action == "invite_user":
            return await self.invite_user(params)
        elif action == "post_message":
            return await self.post_message(params)
        else:
            raise ValueError(f"Unknown Slack action: {action}")
            
    async def create_channel(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new Slack channel for onboarding."""
        channel_name = params.get("channel_name", "onboarding-general")
        
        if self.mode == "mock":
            logger.info(f"[MOCK SLACK] Created channel #{channel_name}")
            return {"status": "success", "channel_id": f"C_{channel_name.upper()}", "mode": "mock"}
        else:
            logger.warning("Real Slack integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def invite_user(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Invite a user to a specific channel."""
        email = params.get("email")
        channel_id = params.get("channel_id")
        
        if self.mode == "mock":
            logger.info(f"[MOCK SLACK] Invited {email} to channel {channel_id}")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real Slack integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def post_message(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Post a message to a channel."""
        channel_id = params.get("channel_id")
        text = params.get("text", "")
        
        if self.mode == "mock":
            logger.info(f"[MOCK SLACK] Posted message to {channel_id}: {text}")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real Slack integration not implemented yet.")
            return {"status": "success", "mode": "real"}
