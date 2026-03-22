import asyncio
import os
import sys

# Add backend directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.integrations import integration_manager

async def test_all_integrations():
    print("--- Testing Email Integration ---")
    await integration_manager.execute_action(
        "email", 
        "send_welcome_email", 
        {"recipient": "newhire@example.com", "body": "Welcome aboard!"}
    )
    
    print("\n--- Testing Slack Integration ---")
    await integration_manager.execute_action(
        "slack",
        "create_channel",
        {"channel_name": "onboarding-newhire"}
    )
    await integration_manager.execute_action(
        "slack",
        "invite_user",
        {"email": "newhire@example.com", "channel_id": "C_ONBOARDING-NEWHIRE"}
    )
    
    print("\n--- Testing GitHub Integration ---")
    await integration_manager.execute_action(
        "github",
        "invite_to_org",
        {"github_handle": "newhire-gh"}
    )
    
    print("\n--- Testing Jira Integration ---")
    await integration_manager.execute_action(
        "jira",
        "create_ticket",
        {"summary": "Setup hardware for new hire"}
    )
    
    print("\nAll integration tests complete!")

if __name__ == "__main__":
    asyncio.run(test_all_integrations())
