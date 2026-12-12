"""Labsheet 5 reference solution: Tic Tac Toe with Minimax and Alpha-beta.

This follows the structure of the lecturer's labsheet code: a Game class whose
max() and min() return (value, x, y). Two changes from the labsheet:

1. The indentation is repaired. In the labsheet PDF, the body of is_valid and
   every method after it (is_end, max, min, play) sit at module level, so
   pasting the code as printed fails.
2. It adds the alpha-beta versions max_alpha_beta() and min_alpha_beta(),
   a node counter, and a play() that can use either algorithm.

Conventions taken from the labsheet:
  X = human = MIN player, and X moves first.  O = AI = MAX player.
  Evaluation: -1 if X wins, 0 for a tie, +1 if O wins.
  Initial bounds: maxv = -2 and minv = 2 ("worse than the worst case").
  Children are tried in row-major order (i, then j), and a value replaces the
  current best only if it is strictly better, so ties keep the first move found.

Usage:
  python3 lab5_tictactoe_alphabeta.py           # play against the AI (alpha-beta)
  python3 lab5_tictactoe_alphabeta.py minimax   # play using plain minimax
  python3 lab5_tictactoe_alphabeta.py test      # run the non-interactive checks
"""
import sys
import time


class Game:
    def __init__(self):
        self.nodes = 0          # number of max()/min() calls (search nodes)
        self.initialize_game()

    def initialize_game(self):
        self.current_state = [['.', '.', '.'],
                              ['.', '.', '.'],
                              ['.', '.', '.']]
        # Player X always plays first
        self.player_turn = 'X'

    def draw_board(self):
        for i in range(0, 3):
            for j in range(0, 3):
                print('{}|'.format(self.current_state[i][j]), end=" ")
            print()
        print()

    # Determines if the made move is a legal move
    def is_valid(self, px, py):
        if px < 0 or px > 2 or py < 0 or py > 2:
            return False
        elif self.current_state[px][py] != '.':
            return False
        else:
            return True

    # Checks if the game has ended and returns the winner in each case:
    # 'X', 'O', '.' (tie) or None (game still running)
    def is_end(self):
        s = self.current_state
        # Vertical win
        for i in range(0, 3):
            if s[0][i] != '.' and s[0][i] == s[1][i] == s[2][i]:
                return s[0][i]
        # Horizontal win
        for i in range(0, 3):
            if s[i] == ['X', 'X', 'X']:
                return 'X'
            elif s[i] == ['O', 'O', 'O']:
                return 'O'
        # Main diagonal win
        if s[0][0] != '.' and s[0][0] == s[1][1] == s[2][2]:
            return s[0][0]
        # Second diagonal win
        if s[0][2] != '.' and s[0][2] == s[1][1] == s[2][0]:
            return s[0][2]
        # Is whole board full?
        for i in range(0, 3):
            for j in range(0, 3):
                if s[i][j] == '.':
                    return None
        # It's a tie!
        return '.'

    def terminal_value(self):
        result = self.is_end()
        if result == 'X':
            return -1
        elif result == 'O':
            return 1
        elif result == '.':
            return 0
        return None

    # ----------------------------------------------------------- plain minimax
    # Player 'O' is max, in this case AI
    def max(self):
        self.nodes += 1
        maxv = -2
        px = None
        py = None
        v = self.terminal_value()
        if v is not None:
            return (v, 0, 0)
        for i in range(0, 3):
            for j in range(0, 3):
                if self.current_state[i][j] == '.':
                    self.current_state[i][j] = 'O'
                    (m, min_i, min_j) = self.min()
                    if m > maxv:
                        maxv = m
                        px = i
                        py = j
                    self.current_state[i][j] = '.'
        return (maxv, px, py)

    # Player 'X' is min, in this case human
    def min(self):
        self.nodes += 1
        minv = 2
        qx = None
        qy = None
        v = self.terminal_value()
        if v is not None:
            return (v, 0, 0)
        for i in range(0, 3):
            for j in range(0, 3):
                if self.current_state[i][j] == '.':
                    self.current_state[i][j] = 'X'
                    (m, max_i, max_j) = self.max()
                    if m < minv:
                        minv = m
                        qx = i
                        qy = j
                    self.current_state[i][j] = '.'
        return (minv, qx, qy)

    # -------------------------------------------------------------- alpha-beta
    # alpha = best value MAX can already guarantee on the path to the root
    # beta  = best value MIN can already guarantee on the path to the root
    def max_alpha_beta(self, alpha, beta):
        self.nodes += 1
        maxv = -2
        px = None
        py = None
        v = self.terminal_value()
        if v is not None:
            return (v, 0, 0)
        for i in range(0, 3):
            for j in range(0, 3):
                if self.current_state[i][j] == '.':
                    self.current_state[i][j] = 'O'
                    (m, min_i, min_j) = self.min_alpha_beta(alpha, beta)
                    self.current_state[i][j] = '.'   # undo before any return
                    if m > maxv:
                        maxv = m
                        px = i
                        py = j
                    # MIN above will never let play reach here: prune
                    if maxv >= beta:
                        return (maxv, px, py)
                    if maxv > alpha:
                        alpha = maxv
        return (maxv, px, py)

    def min_alpha_beta(self, alpha, beta):
        self.nodes += 1
        minv = 2
        qx = None
        qy = None
        v = self.terminal_value()
        if v is not None:
            return (v, 0, 0)
        for i in range(0, 3):
            for j in range(0, 3):
                if self.current_state[i][j] == '.':
                    self.current_state[i][j] = 'X'
                    (m, max_i, max_j) = self.max_alpha_beta(alpha, beta)
                    self.current_state[i][j] = '.'   # undo before any return
                    if m < minv:
                        minv = m
                        qx = i
                        qy = j
                    # MAX above will never let play reach here: prune
                    if minv <= alpha:
                        return (minv, qx, qy)
                    if minv < beta:
                        beta = minv
        return (minv, qx, qy)

    # -------------------------------------------------------------------- play
    def best_move(self, use_alpha_beta, player):
        """Return (value, x, y, seconds, nodes) for the player to move."""
        self.nodes = 0
        start = time.time()
        if player == 'X':
            r = self.min_alpha_beta(-2, 2) if use_alpha_beta else self.min()
        else:
            r = self.max_alpha_beta(-2, 2) if use_alpha_beta else self.max()
        end = time.time()
        return r + (end - start, self.nodes)

    def play(self, use_alpha_beta=True):
        while True:
            self.draw_board()
            self.result = self.is_end()

            # Printing the appropriate message if the game has ended
            if self.result is not None:
                if self.result == 'X':
                    print('The winner is X!')
                elif self.result == 'O':
                    print('The winner is O!')
                elif self.result == '.':
                    print("It's a tie!")
                self.initialize_game()
                return

            # If it's player's turn
            if self.player_turn == 'X':
                while True:
                    (m, qx, qy, t, n) = self.best_move(use_alpha_beta, 'X')
                    print('Evaluation time: {}s ({} nodes)'.format(round(t, 7), n))
                    print('Recommended move: X = {}, Y = {}'.format(qx, qy))
                    px = int(input('Insert the X coordinate: '))
                    py = int(input('Insert the Y coordinate: '))
                    if self.is_valid(px, py):
                        self.current_state[px][py] = 'X'
                        self.player_turn = 'O'
                        break
                    else:
                        print('The move is not valid! Try again.')
            # If it's AI's turn
            else:
                (m, px, py, t, n) = self.best_move(use_alpha_beta, 'O')
                self.current_state[px][py] = 'O'
                self.player_turn = 'X'


# ------------------------------------------------------------ self-test
def _all_states_agree():
    """Check alpha-beta gives the same value and move as minimax on every
    reachable non-terminal position, for whichever player is to move."""
    g = Game()
    seen = {}
    checked = 0

    def walk(to_move):
        nonlocal checked
        key = (''.join(''.join(r) for r in g.current_state), to_move)
        if key in seen or g.is_end() is not None:
            return
        seen[key] = True
        mm = g.best_move(False, to_move)[:3]
        ab = g.best_move(True, to_move)[:3]
        assert mm == ab, (key, mm, ab)
        checked += 1
        nxt = 'O' if to_move == 'X' else 'X'
        for i in range(3):
            for j in range(3):
                if g.current_state[i][j] == '.':
                    g.current_state[i][j] = to_move
                    walk(nxt)
                    g.current_state[i][j] = '.'

    walk('X')
    return checked


def _ai_never_loses():
    """Let X try every possible sequence of moves against the AI (O plays the
    alpha-beta move). Return the set of final results reached."""
    g = Game()
    results = set()

    def x_turn():
        r = g.is_end()
        if r is not None:
            results.add(r)
            return
        for i in range(3):
            for j in range(3):
                if g.current_state[i][j] == '.':
                    g.current_state[i][j] = 'X'
                    o_turn()
                    g.current_state[i][j] = '.'

    def o_turn():
        r = g.is_end()
        if r is not None:
            results.add(r)
            return
        (_, px, py, _, _) = g.best_move(True, 'O')
        g.current_state[px][py] = 'O'
        x_turn()
        g.current_state[px][py] = '.'

    x_turn()
    return results


def self_test():
    g = Game()
    v1, x1, y1, t1, n1 = g.best_move(False, 'X')
    v2, x2, y2, t2, n2 = g.best_move(True, 'X')
    print('Empty board, X (MIN) to move')
    print('  minimax   : value {}, move ({}, {}), {} nodes, {:.4f}s'.format(v1, x1, y1, n1, t1))
    print('  alpha-beta: value {}, move ({}, {}), {} nodes, {:.4f}s'.format(v2, x2, y2, n2, t2))
    assert (v1, x1, y1) == (0, 0, 0) and n1 == 549946
    assert (v2, x2, y2) == (0, 0, 0) and n2 == 18297

    # The AI's reply to each opening move of X (first AI evaluation of a game)
    print('AI (O, MAX) reply after each first move of X, minimax nodes vs alpha-beta nodes:')
    for i in range(3):
        for j in range(3):
            g.initialize_game()
            g.current_state[i][j] = 'X'
            a = g.best_move(False, 'O')
            b = g.best_move(True, 'O')
            assert a[:3] == b[:3]
            print('  X at ({}, {}): O plays ({}, {}), value {}, nodes {} vs {}'.format(
                i, j, a[1], a[2], a[0], a[4], b[4]))

    n = _all_states_agree()
    print('Alpha-beta matches minimax (value and move) on all {} reachable positions'.format(n))
    res = _ai_never_loses()
    print('Results over every X strategy against the AI: {}'.format(sorted(res)))
    assert 'X' not in res
    print('All checks passed.')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg == 'test':
        self_test()
    else:
        Game().play(use_alpha_beta=(arg != 'minimax'))
