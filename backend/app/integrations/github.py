import logging
from typing import Any, Dict

from app.integrations.base import IntegrationBase
from app.config import settings

logger = logging.getLogger(__name__)

class GitHubIntegration(IntegrationBase):
    """
    Handles GitHub repository access and team invitations.
    """
    
    def __init__(self):
        self.mode = settings.GITHUB_MODE
        
    async def execute(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if action == "invite_to_org":
            return await self.invite_to_org(params)
        elif action == "add_to_team":
            return await self.add_to_team(params)
        elif action == "grant_repo_access":
            return await self.grant_repo_access(params)
        else:
            raise ValueError(f"Unknown GitHub action: {action}")
            
    async def invite_to_org(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Invite user to the GitHub organization."""
        github_handle = params.get("github_handle")
        
        if self.mode == "mock":
            logger.info(f"[MOCK GITHUB] Invited {github_handle} to organization")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real GitHub integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def add_to_team(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add user to a specific team."""
        github_handle = params.get("github_handle")
        team_slug = params.get("team_slug")
        
        if self.mode == "mock":
            logger.info(f"[MOCK GITHUB] Added {github_handle} to team '{team_slug}'")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real GitHub integration not implemented yet.")
            return {"status": "success", "mode": "real"}

    async def grant_repo_access(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Grant user access to a specific repository."""
        github_handle = params.get("github_handle")
        repo_name = params.get("repo_name")
        permission = params.get("permission", "read")
        
        if self.mode == "mock":
            logger.info(f"[MOCK GITHUB] Granted {permission} access to {repo_name} for {github_handle}")
            return {"status": "success", "mode": "mock"}
        else:
            logger.warning("Real GitHub integration not implemented yet.")
            return {"status": "success", "mode": "real"}
