#!/usr/bin/env python

import asyncio
import json

from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosedOK

import connect4


async def handler(websocket):
    game = connect4.Connect4()
    while True:
        try:
            message = await websocket.recv()
        except ConnectionClosedOK:
            break
            
        response = json.loads(message)
        if 'type' not in response:
            raise Exception(f'"type" identifier not in message. {response}')
        if response['type'] != 'play': 
            raise Exception(f'Unexpected response type: {response["type"]}.')
        
        print(f'Consuming move: {response}')
        try:
            if game.last_player == connect4.PLAYER1: 
                # now it's PLAYER2's move
                cur_player = connect4.PLAYER2
            else:
                # now it's PLAYER1's move
                cur_player = connect4.PLAYER1

            row = game.play(cur_player, response['column'])
        except ValueError:
            await websocket.send(json.dumps({
                'type': 'error',
                'player': cur_player
            }))
        
        await websocket.send(json.dumps({
            'type': 'play',
            'player': cur_player,
            'column': response['column'],
            'row': row 
        }))

        if game.last_player_won:
            await websocket.send(json.dumps({
                'type': 'win',
                'player': game.last_player
            }))
        

async def main():
    async with serve(handler, "", 8001) as server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())