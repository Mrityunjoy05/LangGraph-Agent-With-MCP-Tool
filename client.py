from client.client_manager import ClientManager
import asyncio

import sys
from pathlib import Path

async def main():
    manager = ClientManager()
    print(manager.is_initialised)
    agent = manager.client_initialization()
    print(manager.is_initialised)
    tools = await manager.get_client_tools()
    print(tools)
    print('\nMCP Tools :- \n')
    for i in tools:
        print(i)
        print()
    print(manager.base_dir)
    print(manager.server_dir)
    
    print("\n File Dir :- \n")
    file_dir = Path(__file__).parent.parent
    print(file_dir)

asyncio.run(main())
