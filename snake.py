#!/usr/bin/env python3
"""Learn2Slither — train/evaluate a Q-learning snake.

Examples:
  ./snake.py -sessions 100 -save models/100sess.json -visual off
  ./snake.py -visual on -load models/100sess.json -sessions 10 -dontlearn -step-by-step
"""
import argparse
import time
from environment import SnakeGame, DIRECTIONS
from agent import Agent

MAX_STEPS = 1000


def print_vision(game, action):
    lines = game.vision_lines()
    print(game.render_board())
    for d in DIRECTIONS:
        print(f'  {d:<5}: {"".join(lines[d])}')
    print(f'  action -> {DIRECTIONS[action]}\n')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('-sessions', type=int, default=1)
    p.add_argument('-save')
    p.add_argument('-load')
    p.add_argument('-visual', choices=['on', 'off'], default='on')
    p.add_argument('-dontlearn', action='store_true')
    p.add_argument('-step-by-step', dest='step', action='store_true')
    p.add_argument('-speed', type=float, default=0.08, help='seconds between frames (visual on)')
    p.add_argument('-seed', type=int)
    args = p.parse_args()

    if args.load:
        agent = Agent.load(args.load)
        print(f'Load trained model from {args.load}')
    else:
        agent = Agent(seed=args.seed)
    if args.dontlearn:
        agent.learning = False
        agent.epsilon = 0.0

    window = None
    if args.visual == 'on':
        from gui import BoardWindow
        window = BoardWindow(10)

    max_length = 0
    max_duration = 0
    for session in range(args.sessions):
        # each session is a fresh random board; base seed keeps the run reproducible
        game_seed = None if args.seed is None else args.seed + session
        game = SnakeGame(seed=game_seed)
        state = game.state()
        steps = 0
        while not game.done and steps < MAX_STEPS:
            action = agent.choose(state)
            if window or args.step:
                print_vision(game, action)
            next_state, reward, done = game.step(DIRECTIONS[action])
            agent.learn(state, action, reward, next_state, done)
            state = next_state
            steps += 1
            max_length = max(max_length, game.length())
            if window:
                window.draw(game)
                time.sleep(args.speed)
            if args.step:
                input('  [enter] to step...')
        max_duration = max(max_duration, steps)
        agent.decay()

    print(f'Game over, max length = {max_length}, max duration = {max_duration}')
    if args.save:
        agent.save(args.save)
        print(f'Save learning state in {args.save}')
    if window:
        window.close()


if __name__ == '__main__':
    main()
