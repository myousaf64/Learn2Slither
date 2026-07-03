"""Self-check for Learn2Slither. Run: python3 test_snake.py

- environment mechanics (grow/shrink/death, vision-only state)
- learning: a trained agent survives markedly longer than an untrained one
"""
from environment import SnakeGame, DIRECTIONS
from agent import Agent

MAX_STEPS = 1000


def mechanics():
    g = SnakeGame(seed=1)
    assert g.length() == 3
    assert len(g.green) == 2 and len(g.red) == 1
    # state is exactly 4 directions x 3 bools (vision only, nothing more)
    st = g.state()
    assert len(st) == 4 and all(len(d) == 3 for d in st)
    # forced growth: drop a green apple right in front of the head
    hr, hc = g.snake[0]
    # find a direction whose next cell is on the board and not the body
    for d, (dr, dc) in [('UP', (-1, 0)), ('DOWN', (1, 0)), ('LEFT', (0, -1)), ('RIGHT', (0, 1))]:
        nc = (hr + dr, hc + dc)
        if 0 <= nc[0] < 10 and 0 <= nc[1] < 10 and nc not in g.snake:
            g.green = [nc]
            g.red = []
            _, reward, done = g.step(d)
            assert not done and g.length() == 4 and reward > 0
            break
    print('mechanics: ok')


def run_session(game, agent):
    state = game.state()
    steps = 0
    while not game.done and steps < MAX_STEPS:
        a = agent.choose(state)
        next_state, r, done = game.step(DIRECTIONS[a])
        agent.learn(state, a, r, next_state, done)
        state = next_state
        steps += 1
    return game.length(), steps


def train(sessions, seed=0):
    agent = Agent(seed=seed)
    for _ in range(sessions):
        run_session(SnakeGame(), agent)
        agent.decay()
    return agent


def evaluate(agent, games=100):
    agent.learning = False
    agent.epsilon = 0.0
    durations, lengths = [], []
    for _ in range(games):
        g = SnakeGame()
        length, steps = run_session(g, agent)
        durations.append(steps)
        lengths.append(g.length())
    return sum(durations) / len(durations), max(lengths)


if __name__ == '__main__':
    mechanics()
    untrained_dur, _ = evaluate(Agent(seed=0))
    agent = train(500)
    trained_dur, trained_maxlen = evaluate(agent)
    print(f'untrained avg duration: {untrained_dur:.1f}')
    print(f'trained(500) avg duration: {trained_dur:.1f}, max length seen: {trained_maxlen}')
    assert trained_dur > untrained_dur * 1.5, 'agent did not learn to survive longer'
    print('OK: Learn2Slither checks pass')
