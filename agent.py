"""Q-learning agent: a Q-table keyed by the snake's distilled vision.

Q(s,a) <- Q(s,a) + alpha * (r + gamma * max_a' Q(s',a') - Q(s,a))
Epsilon-greedy exploration. Models export/import to a JSON file (the Q-table plus
hyper-parameters), and a `-dontlearn` mode freezes the table for evaluation.
"""
import json
import random
from environment import DIRECTIONS


def _key(state):
    """Encode the tuple-of-tuples state as a compact string for JSON."""
    return ''.join('1' if b else '0' for d in state for b in d)


class Agent:
    def __init__(self, alpha=0.1, gamma=0.9, epsilon=1.0,
                 epsilon_min=0.01, epsilon_decay=0.995, seed=None):
        self.q = {}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = random.Random(seed)
        self.learning = True

    def _row(self, state):
        return self.q.setdefault(_key(state), [0.0, 0.0, 0.0, 0.0])

    def choose(self, state):
        row = self._row(state)
        if self.learning and self.rng.random() < self.epsilon:
            return self.rng.randrange(len(DIRECTIONS))
        best = max(row)
        return self.rng.choice([i for i, v in enumerate(row) if v == best])

    def learn(self, state, action, reward, next_state, done):
        if not self.learning:
            return
        row = self._row(state)
        target = reward if done else reward + self.gamma * max(self._row(next_state))
        row[action] += self.alpha * (target - row[action])

    def decay(self):
        if self.learning:
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def save(self, path):
        with open(path, 'w') as f:
            json.dump({'q': self.q, 'alpha': self.alpha, 'gamma': self.gamma,
                       'epsilon': self.epsilon}, f)

    @classmethod
    def load(cls, path):
        with open(path) as f:
            data = json.load(f)
        agent = cls(alpha=data.get('alpha', 0.1), gamma=data.get('gamma', 0.9),
                    epsilon=data.get('epsilon', 0.0))
        agent.q = data['q']
        return agent
